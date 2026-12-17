import csv, io, json, re, time
from functools import wraps
from collections import Counter
from flask import Blueprint, current_app, render_template, request, redirect, flash, jsonify, abort, Response, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db
from .models import User, Attempt, HintUsage, Assessment, MisconceptionEvent, Activity, RecommendationLog, Feedback
from .services.query_evaluator import QueryError
from .services.assessment_service import questions, SUPPLEMENTARY
web=Blueprint('web',__name__)
def ontology(): return current_app.extensions['ontology']
def tutor(): return current_app.extensions['tutor']
def admin_required(f):
    @wraps(f)
    @login_required
    def wrapped(*args,**kwargs):
        if current_user.role!='admin': abort(403)
        return f(*args,**kwargs)
    return wrapped
def payload():
    data=request.get_json(silent=True)
    if not isinstance(data,dict): abort(400,description='A JSON object is required')
    return data
def concept(key):
    if key not in ontology().concepts: abort(404)
    return ontology().describe(key)
def exercise(key):
    if not isinstance(key,str): abort(400,description='Exercise identifier must be text')
    e=ontology().entities.get(key)
    if e is None or ontology().onto.Exercise not in e.is_a: abort(404)
    return e
def active_assessment(): return Assessment.query.filter_by(user_id=current_user.id,completed=False).first()
def goal(): return current_user.objective if current_user.objective in ontology().concepts else None
def progress(user):
    scores=tutor().scores(user); attempts=Attempt.query.filter_by(user_id=user.id).all()
    practice=[a for a in attempts if a.assessment_id is None]
    return {'scores':scores,'mastered':sum(s is not None and s>=current_app.config['MASTERY_THRESHOLD'] for s in scores.values()),
      'completed':len({a.exercise_iri for a in practice if a.correct}), 'attempts':len(practice),
      'accuracy':round(100*sum(a.correct for a in practice)/len(practice)) if practice else 0,
      'seconds':round(sum(a.seconds for a in Activity.query.filter_by(user_id=user.id))),
      'history':[{'date':a.created.isoformat(),'correct':a.correct,'duration':a.duration} for a in attempts[-30:]]}
@web.route('/')
def landing(): return render_template('public.html',page='home',title='Learn SQL intelligently.')
@web.route('/about')
@web.route('/how-it-works')
def about(): return render_template('public.html',page='about' if request.path=='/about' else 'how',title='The knowledge behind your next step')
@web.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        email=request.form.get('email','').strip().lower(); name=request.form.get('name','').strip(); password=request.form.get('password','')
        if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email) or len(email)>254 or not 2<=len(name)<=100 or not 10<=len(password)<=128:
            flash('Enter a name, valid email and a password of 10–128 characters.','error')
        elif User.query.filter_by(email=email).first(): flash('An account with this email already exists.','error')
        else:
            user=User(name=name,email=email,password=generate_password_hash(password)); db.session.add(user); db.session.commit(); login_user(user)
            return redirect('/onboarding')
    return render_template('auth.html',title='Create your account',register=True)
@web.route('/login',methods=['GET','POST'])
def login_page():
    if request.method=='POST':
        failures=session.get('login_failures',[]); failures=[t for t in failures if time.time()-t<60]
        if len(failures)>=8: flash('Too many attempts. Please wait one minute.','error'); return render_template('auth.html',title='Welcome back'),429
        u=User.query.filter_by(email=request.form.get('email','').strip().lower()).first()
        if u and check_password_hash(u.password,request.form.get('password','')):
            session.clear(); login_user(u); return redirect('/admin' if u.role=='admin' else '/dashboard')
        failures.append(time.time()); session['login_failures']=failures; flash('Email or password is incorrect.','error')
    return render_template('auth.html',title='Welcome back')
@web.post('/logout')
@login_required
def logout(): logout_user(); return redirect('/')
@web.route('/onboarding',methods=['GET','POST'])
@web.route('/profile',methods=['GET','POST'])
@login_required
def profile():
    if request.method=='POST':
        current_user.name=request.form.get('name',current_user.name).strip()[:100] or current_user.name
        current_user.experience=request.form.get('experience','None')[:100]
        current_user.skill=request.form.get('skill','Beginner')[:30]
        target=request.form.get('objective','')
        if target not in ontology().concepts: abort(400)
        current_user.objective=target; current_user.onboarded=True; db.session.commit()
        flash('Learning profile saved.','success')
        return redirect('/assessments/diagnostic' if request.path=='/onboarding' else '/profile')
    return render_template('profile.html',title='Your learning profile',onboarding=request.path=='/onboarding')
@web.get('/dashboard')
@login_required
def dashboard():
    if not current_user.onboarded: return redirect('/onboarding')
    recs=tutor().recommendations(tutor().scores(current_user),goal(),current_user)
    return render_template('dashboard.html',title='Your learning overview',p=progress(current_user),recs=recs,activity=Activity.query.filter_by(user_id=current_user.id).order_by(Activity.id.desc()).limit(6).all())
@web.get('/curriculum')
@login_required
def curriculum(): return render_template('curriculum.html',title='SQL learning curriculum',concepts=[concept(k) for k in ontology().path()],scores=tutor().scores(current_user))
@web.get('/learn/<key>')
@login_required
def learn(key):
    c=concept(key)
    if active_assessment(): return redirect('/assessments/'+active_assessment().kind)
    ex=request.args.get('exercise') or c['exercises'][0]['id']
    if ex not in [e['id'] for e in c['exercises']]: abort(404)
    return render_template('workspace.html',title=c['name'],c=c,exercise=ex,scores=tutor().scores(current_user),playground=False)
@web.get('/playground')
@login_required
def playground():
    if active_assessment(): return redirect('/assessments/'+active_assessment().kind)
    return render_template('workspace.html',title='SQL playground',c=None,exercise=None,scores=tutor().scores(current_user),playground=True)
@web.get('/recommendations')
@login_required
def recommendations():
    recs=tutor().recommendations(tutor().scores(current_user),goal(),current_user)
    if recs:
        db.session.add(RecommendationLog(user_id=current_user.id,concept_iri=ontology().concepts[recs[0]['id']].iri,explanation=recs[0]['explanation'])); db.session.commit()
    return render_template('recommendations.html',title='Your next steps',recs=recs)
@web.get('/progress')
@login_required
def learning_progress(): return render_template('progress.html',title='Learning progress',p=progress(current_user),assessments=Assessment.query.filter_by(user_id=current_user.id,completed=True).all(),scores=tutor().scores(current_user))
@web.get('/history')
@login_required
def history(): return render_template('history.html',title='Exercise attempts',attempts=Attempt.query.filter_by(user_id=current_user.id).order_by(Attempt.id.desc()).limit(200).all())
@web.route('/assessments/<kind>',methods=['GET','POST'])
@login_required
def assessment(kind):
    if kind not in ('diagnostic','final'): abort(404)
    a=active_assessment()
    if a and a.kind!=kind: return redirect('/assessments/'+a.kind)
    if request.method=='POST' and not a:
        a=Assessment(user_id=current_user.id,kind=kind); db.session.add(a); db.session.commit()
    return render_template('assessment.html',title=kind.title()+' assessment',kind=kind,a=a,questions=questions(ontology(),kind))
@web.get('/assessment-results/<int:aid>')
@login_required
def assessment_results(aid):
    a=db.get_or_404(Assessment,aid)
    if a.user_id!=current_user.id and current_user.role!='admin': abort(403)
    return render_template('assessment_results.html',title='Assessment results',a=a)
@web.post('/api/assessments/submit')
@login_required
def submit_assessment():
    data=payload(); a=active_assessment()
    if not a: abort(400,description='Start an assessment first')
    answers=data.get('answers')
    if not isinstance(answers,dict) or any(not isinstance(v,str) or len(v)>10000 for v in answers.values()): abort(400)
    qs=questions(ontology(),a.kind)
    if set(answers)!=set(q['id'] for q in qs): abort(400,description='Answer every assessment question')
    responses=[]
    for q in qs:
        query=answers[q['id']]
        if q['type']=='Practical SQL':
            result=tutor().submit(current_user,exercise(q['id']),query,a.id,commit=False)
            if result['status']=='internal_error': abort(503,description='Reference evaluation unavailable; assessment not scored')
            correct=result['correct']; feedback=result['feedback']
        else:
            ref=next(x for x in SUPPLEMENTARY if x['id']==q['id']); correct=query.strip().casefold()==ref['answer'].casefold()
            feedback='Correct.' if correct else 'Revise '+q['concept']+' after this assessment.'
            iri=ontology().concepts[q['concept']].iri
            db.session.add(Attempt(user_id=current_user.id,exercise_iri=iri+'/supplementary/'+q['id'],concept_iri=iri,sql_text=query,correct=correct,status='correct' if correct else 'incorrect_result',feedback=feedback,assessment_id=a.id))
            db.session.flush(); tutor().update(current_user,q['concept'])
        responses.append(dict(id=q['id'],concept=q['concept'],prompt=q['prompt'],correct=correct,feedback=feedback))
    a.responses=responses; a.score=round(100*sum(x['correct'] for x in responses)/len(responses),1); a.completed=True
    db.session.add(Activity(user_id=current_user.id,kind='assessment',detail=a.kind+' assessment completed'))
    db.session.commit(); return jsonify(url='/assessment-results/'+str(a.id))
@web.get('/knowledge-map')
@login_required
def knowledge_map(): return render_template('graph.html',title='Your SQL knowledge map',concepts=[concept(k) for k in ontology().path()])
@web.get('/ontology')
@admin_required
def explorer(): return render_template('explorer.html',title='Ontology explorer',stats=ontology().statistics)
@web.get('/reasoning')
@admin_required
def reasoning(): return render_template('reasoning.html',title='Semantic reasoning demonstration',concepts=ontology().path())
@web.get('/simulator')
@admin_required
def simulator(): return render_template('simulator.html',title='Adaptive learning simulator',concepts=ontology().path())
@web.get('/admin')
@web.get('/admin/students')
@web.get('/admin/exercises')
@web.get('/admin/misconceptions')
@web.get('/admin/evaluation')
@admin_required
def admin():
    users=User.query.order_by(User.id).all(); attempts=Attempt.query.all(); events=MisconceptionEvent.query.all()
    return render_template('admin.html',title={'/admin':'Administration overview','/admin/students':'Student management','/admin/exercises':'Exercise analytics','/admin/misconceptions':'Possible misconceptions','/admin/evaluation':'Evaluation report'}[request.path],users=users,attempts=attempts,events=events,counts=Counter(a.exercise_iri.split('#')[-1] for a in attempts),miscounts=Counter(e.misconception_iri.split('#')[-1] for e in events),assessments=Assessment.query.filter_by(completed=True).all(),feedback=Feedback.query.all())
@web.get('/admin/students/<int:uid>')
@admin_required
def student_detail(uid):
    u=db.get_or_404(User,uid)
    return render_template('student_detail.html',title=u.name+' — learning evidence',u=u,p=progress(u),assessments=Assessment.query.filter_by(user_id=uid,completed=True).all())
@web.get('/admin/export.csv')
@admin_required
def export():
    out=io.StringIO(); writer=csv.writer(out)
    writer.writerow(['participant_id','simulated','pre_score','post_score','improvement','completed_exercises','accuracy','hints','mastered','recommendation_views','mean_query_ms','misconceptions','mastery_json'])
    for u in User.query.filter_by(role='student').all():
        if u.demo and request.args.get('include_demo')!='1': continue
        pre=Assessment.query.filter_by(user_id=u.id,kind='diagnostic',completed=True).order_by(Assessment.id.desc()).first()
        post=Assessment.query.filter_by(user_id=u.id,kind='final',completed=True).order_by(Assessment.id.desc()).first(); p=progress(u)
        ats=Attempt.query.filter_by(user_id=u.id).all()
        writer.writerow([u.id,u.demo,pre.score if pre else '',post.score if post else '',round(post.score-pre.score,2) if pre and post else '',p['completed'],p['accuracy'],HintUsage.query.filter_by(user_id=u.id).count(),p['mastered'],RecommendationLog.query.filter_by(user_id=u.id).count(),round(sum(a.duration for a in ats)/len(ats),3) if ats else '',MisconceptionEvent.query.filter_by(user_id=u.id).count(),json.dumps(p['scores'])])
    return Response(out.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=evaluation.csv'})
@web.post('/feedback')
@login_required
def feedback():
    try: rating=int(request.form.get('rating',0))
    except ValueError: abort(400)
    if rating not in range(1,6): abort(400)
    db.session.add(Feedback(user_id=current_user.id,rating=rating,comment=request.form.get('comment','')[:2000])); db.session.commit(); flash('Your usability feedback has been recorded.','success'); return redirect('/profile')
@web.get('/api/concepts')
@login_required
def api_concepts():
    data=[concept(k) for k in ontology().path()]
    if request.args.get('difficulty'): data=[c for c in data if c['difficulty']==request.args['difficulty']]
    if request.args.get('category'): data=[c for c in data if request.args['category'] in c['category']]
    return jsonify(data=data)
@web.get('/api/concepts/<key>')
@login_required
def api_concept(key): return jsonify(data=concept(key))
@web.get('/api/concepts/<key>/prerequisites')
@login_required
def api_prerequisites(key):
    c=concept(key); return jsonify(data={'direct':c['direct'],'all':c['prerequisites'],'inferred_only':sorted(set(c['prerequisites'])-set(c['direct'])),'method':ontology().method})
@web.get('/api/concepts/<key>/exercises')
@login_required
def api_exercises(key): return jsonify(data=concept(key)['exercises'])
@web.get('/api/ontology/statistics')
@login_required
def statistics(): return jsonify(data=dict(ontology().statistics,method=ontology().method,reasoner_error=ontology().reasoner_error if current_user.role=='admin' else ''))
@web.get('/api/ontology/graph')
@login_required
def graph():
    g=ontology().graph(request.args.get('inferred')=='1'); scores=tutor().scores(current_user)
    for n in g['nodes']:
        k=n['data']['id']; score=scores.get(k); threshold=current_app.config['MASTERY_THRESHOLD']
        eligible=all(scores.get(p) is not None and scores[p]>=threshold for p in ontology().closure(k))
        n['data']['score']=score; n['data']['status']='mastered' if score is not None and score>=threshold else 'revision' if score is not None else 'available' if eligible else 'unassessed'
    return jsonify(data=g)
@web.get('/api/recommendations')
@login_required
def api_recommendations(): return jsonify(data=tutor().recommendations(tutor().scores(current_user),goal(),current_user))
@web.get('/api/progress')
@login_required
def api_progress(): return jsonify(data=progress(current_user))
@web.post('/api/sql/execute')
@login_required
def execute():
    if active_assessment(): abort(403,description='Use the formal assessment submission')
    try: return jsonify(data=current_app.extensions['evaluator'].execute(payload().get('query')))
    except QueryError as e: return jsonify(error=str(e),status=e.status),422
@web.post('/api/exercises/submit')
@login_required
def submit():
    if active_assessment(): abort(403,description='Finish the assessment before practising')
    data=payload(); e=exercise(data.get('exercise')); sql=data.get('query')
    if not isinstance(sql,str) or len(sql)>10000: abort(400)
    result=tutor().submit(current_user,e,sql)
    scores=tutor().scores(current_user)
    result['mastery']=scores.get(ontology().first(e,'assessesConcept').name)
    result['recommendations']=tutor().recommendations(scores,goal(),current_user)[:3]
    return jsonify(data=result)
@web.post('/api/exercises/hint')
@login_required
def hint():
    if active_assessment(): abort(403,description='Hints and solutions are disabled during assessments')
    data=payload(); e=exercise(data.get('exercise')); hints=ontology().hints(e)
    count=Attempt.query.filter_by(user_id=current_user.id,exercise_iri=e.iri).count()
    if data.get('solution') is True:
        db.session.add(HintUsage(user_id=current_user.id,exercise_iri=e.iri,level=4,attempts_before=count)); db.session.commit()
        return jsonify(data={'text':ontology().first(e,'expectedQuery'),'level':4})
    used=HintUsage.query.filter_by(user_id=current_user.id,exercise_iri=e.iri).filter(HintUsage.level<=3).count(); level=min(used,len(hints)-1)
    if not hints: return jsonify(error='No hints available'),404
    text=ontology().first(hints[level],'hintText'); expected=ontology().first(e,'expectedQuery').strip().rstrip(';')
    if expected.casefold() in text.casefold(): text=ontology().first(hints[max(0,level-1)],'hintText')+' [The next ontology hint contains the reference answer. Use Reveal solution to request it explicitly.]'
    db.session.add(HintUsage(user_id=current_user.id,exercise_iri=e.iri,level=level+1,attempts_before=count)); db.session.commit()
    return jsonify(data={'text':text,'level':level+1})
@web.post('/api/activity')
@login_required
def activity():
    data=payload(); seconds=data.get('seconds',0)
    if isinstance(seconds,bool) or not isinstance(seconds,(int,float)) or not 0<=seconds<=60: abort(400)
    db.session.add(Activity(user_id=current_user.id,kind='study',detail='Active learning workspace',seconds=seconds)); db.session.commit(); return jsonify(ok=True)
@web.post('/api/reasoning/simulate')
@admin_required
def simulate():
    data=payload(); scores=data.get('scores',{}); target=data.get('target') or None
    if not isinstance(scores,dict) or target is not None and target not in ontology().concepts: abort(400)
    for k,v in scores.items():
        if k not in ontology().concepts or (v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not 0<=v<=100)): abort(400)
    return jsonify(data=tutor().recommendations(scores,target))
@web.get('/api/ontology/inspect/<key>')
@admin_required
def inspect(key):
    c=concept(key); obj=ontology().concepts[key]
    c['misconceptions']=[{'iri':m.iri,'pattern':ontology().first(m,'errorPattern'),'feedback':ontology().first(m,'feedbackText'),'gaps':[g.name for g in ontology().values(m,'indicatesKnowledgeGap')]} for m in ontology().values(obj,'hasMisconception')]
    c['hints']={e.name:[ontology().first(h,'hintText') for h in ontology().hints(e)] for e in ontology().exercises(key)}
    return jsonify(data=c)
