"""Transparent experimental mastery and explainable prerequisite scheduling."""
from flask import current_app
from .query_evaluator import QueryError
from ..models import Attempt, HintUsage, Mastery, MisconceptionEvent
from ..extensions import db
class Tutor:
    def __init__(self,ontology,evaluator): self.o=ontology; self.e=evaluator
    def scores(self,user): return {k:next((m.score for m in Mastery.query.filter_by(user_id=user.id,concept_iri=c.iri)),None) for k,c in self.o.concepts.items()}
    def update(self,user,key):
        iri=self.o.concepts[key].iri
        attempts=Attempt.query.filter_by(user_id=user.id,concept_iri=iri).order_by(Attempt.id).all()
        practice=[a for a in attempts if a.assessment_id is None and a.status not in ('internal_error','restricted_operation','timeout','result_limit')]
        # Latest evidence for each exercise lets successful revision recover from early errors.
        latest={a.exercise_iri:a for a in practice}
        assessment=[a for a in attempts if a.assessment_id is not None and a.status!='internal_error']
        parts={}
        if latest:
            parts['practice']=100*sum(a.correct for a in latest.values())/len(latest)
            correct=[a for a in latest.values() if a.correct]
            independent=0
            for a in correct:
                hint=HintUsage.query.filter_by(user_id=user.id,exercise_iri=a.exercise_iri).filter(HintUsage.created<=a.created).first()
                if hint is None: independent+=1
            parts['independence']=100*independent/len(latest)
        if assessment:
            last_id=max(a.assessment_id for a in assessment)
            relevant=[a for a in assessment if a.assessment_id==last_id]
            parts['assessment']=100*sum(a.correct for a in relevant)/len(relevant)
        weights=current_app.config['MASTERY_WEIGHTS']
        score=sum(weights[k]*v for k,v in parts.items())/sum(weights[k] for k in parts) if parts else None
        m=Mastery.query.filter_by(user_id=user.id,concept_iri=iri).first()
        if not m: m=Mastery(user_id=user.id,concept_iri=iri); db.session.add(m)
        m.score=round(score,2) if score is not None else None; m.evidence=parts
        db.session.flush(); return m
    def recommendations(self,scores,target=None,user=None):
        threshold=current_app.config['MASTERY_THRESHOLD']; result=[]
        path=self.o.path(target)
        events=MisconceptionEvent.query.filter_by(user_id=user.id).all() if user else []
        gap_iris=[]
        for event in events:
            obj=self.o.world[event.misconception_iri]
            if obj: gap_iris.extend(x.iri for x in self.o.values(obj,'indicatesKnowledgeGap'))
        for k in path:
            if scores.get(k) is not None and scores[k]>=threshold: continue
            prereqs=self.o.closure(k)
            missing=[p for p in sorted(prereqs) if scores.get(p) is not None and scores[p]<threshold]
            unknown=[p for p in sorted(prereqs) if scores.get(p) is None]
            eligible=not missing and not unknown
            own=scores.get(k)
            action='Start with an assessment or lesson' if own is None else 'Revise and practise'
            why=(f'{k.replace("_"," ")} is available because its ontology prerequisites are mastered.' if eligible and prereqs else
                 f'{k.replace("_"," ")} is foundational: the ontology asserts no direct prerequisites.' if not prereqs else
                 f'Before {k.replace("_"," ")}, revise {", ".join(missing) or "no confirmed weak prerequisites"}; assess {", ".join(unknown) or "no unassessed prerequisites"}.')
            if self.o.concepts[k].iri in gap_iris: why+=' Previous possible misconceptions support additional revision.'
            result.append({'id':k,'target':target or k,'score':own,'threshold':threshold,'eligible':eligible,'missing':missing,'unassessed':unknown,'relationship':'hasDirectPrerequisite / hasPrerequisite','action':action,'explanation':why,'method':self.o.method,'exercises':[e.name for e in self.o.exercises(k)]})
        return result
    def misconceptions(self,key,query,result):
        if result['correct'] or result['status'] in ('internal_error','restricted_operation','timeout'): return []
        tree=None
        try: tree=self.e.parse(query)
        except QueryError: pass
        candidates=[]
        c=self.o.concepts[key]
        for m in self.o.values(c,'hasMisconception'):
            pattern=str(self.o.first(m,'errorPattern')).lower()
            pattern_match=bool(pattern and pattern in result['feedback'].lower())
            missing=tree is not None and not self.e.demonstrates(tree,key)
            # A failed result on a structurally relevant query is only a possible misconception.
            semantic_mismatch=tree is not None and result['status']=='incorrect_result'
            if pattern_match or missing or semantic_mismatch:
                candidates.append({'iri':m.iri,'feedback':self.o.first(m,'feedbackText'),'gaps':[x.name for x in self.o.values(m,'indicatesKnowledgeGap')],'evidence':'Possible conceptual misunderstanding; '+('required AST structure absent' if missing else 'ontology error pattern matched' if pattern_match else 'query result differs; conceptual cause is uncertain')})
        return candidates
    def submit(self,user,exercise,query,assessment_id=None,commit=True):
        concepts=self.o.values(exercise,'assessesConcept')
        if not concepts: raise ValueError('Exercise has no associated concept')
        key=concepts[0].name
        result=self.e.evaluate(query,self.o.first(exercise,'expectedQuery'),key,bool(self.o.first(exercise,'requiresOrdering',False)))
        a=Attempt(user_id=user.id,exercise_iri=exercise.iri,concept_iri=self.o.concepts[key].iri,sql_text=query,correct=result['correct'],status=result['status'],feedback=result['feedback'],duration=result.get('duration',0),assessment_id=assessment_id)
        db.session.add(a); db.session.flush()
        result['misconceptions']=self.misconceptions(key,query,result)
        for m in result['misconceptions']: db.session.add(MisconceptionEvent(user_id=user.id,attempt_id=a.id,misconception_iri=m['iri'],evidence=m['evidence']))
        if result['status']!='internal_error': self.update(user,key)
        if commit: db.session.commit()
        else: db.session.flush()
        return result
