"""Build a source submission without local accounts, secrets or installed packages."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = (
    '.env.example', '.gitignore', 'app.py', 'config.py',
    'IMPLEMENTATION_PROGRESS.md', 'pytest.ini', 'README.md',
    'requirements.txt', 'requirements-lock.txt', 'run.bat', 'setup.bat',
    'SQLMentor.owl',
)
SOURCE_FOLDERS = ('application', 'database', 'docs', 'scripts', 'tests')
EXCLUDED_PARTS = {'__pycache__', '.pytest_cache'}


def build_submission():
    expected_hash = (ROOT / 'docs/original_ontology.sha256').read_text().strip()
    if sha256((ROOT / 'SQLMentor.owl').read_bytes()).hexdigest() != expected_hash:
        raise RuntimeError('The original ontology integrity check failed.')

    files = [ROOT / name for name in ROOT_FILES]
    for folder in SOURCE_FOLDERS:
        files.extend(
            path for path in (ROOT / folder).rglob('*')
            if path.is_file()
            and not EXCLUDED_PARTS.intersection(path.relative_to(ROOT).parts)
            and path.suffix not in {'.pyc', '.pyo'}
        )

    destination = ROOT / 'SQLMentor.zip'
    temporary = ROOT / '.submission-build.zip'
    try:
        with ZipFile(temporary, 'w', compression=ZIP_DEFLATED) as archive:
            for path in sorted(files):
                archive.write(path, path.relative_to(ROOT).as_posix())

        with ZipFile(temporary) as archive:
            if archive.testzip() is not None:
                raise RuntimeError('Submission ZIP integrity check failed.')
            names = set(archive.namelist())
            if any(name.startswith(('instance/', '.venv/', '.git/')) for name in names):
                raise RuntimeError('Local runtime data must not enter the submission.')
            if 'scripts/package_submission.py' not in names:
                raise RuntimeError('Submission packaging script is missing.')
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)

    print(f'Submission ready: {destination}')
    print(f'{len(files)} files; {destination.stat().st_size:,} bytes')
    print('Includes source, ontology, tests, reports and licensed frontend assets.')
    print('Excludes installed packages, local databases, credentials and caches.')
    return destination


if __name__ == '__main__':
    build_submission()
