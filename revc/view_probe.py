"""Run local interaction checks in a temporary Chromium profile. Never open a real profile."""
import argparse
from pathlib import Path
import shutil
import subprocess as sp
import tempfile

from .review import HERE, VIEW, DEST, check


def launch(width, height, dark=False, route='', capture=None, test=False, executable='chromium'):
    exe = shutil.which(executable)
    check(exe, 'Chromium unavailable. Browser interactions were not checked.')
    with tempfile.TemporaryDirectory(prefix='review-') as temp:
        root = Path(temp)
        path = DEST
        if test:
            path = root / 'test.html'
            script = (VIEW / 'test.js').read_text()
            path.write_text(DEST.read_text().replace('</body>', '<script>'+script+'</script></body>'))
        args = [exe, '--headless', '--no-first-run', '--no-default-browser-check',
                '--disable-background-networking', '--disable-sync', '--disable-component-update',
                '--disable-extensions', '--disable-gpu', '--disable-crash-reporter',
                '--disable-features=Translate', '--host-resolver-rules=MAP * ~NOTFOUND',
                '--user-data-dir='+str(root/'profile'), '--force-device-scale-factor=1',
                f'--window-size={width},{height}', '--dump-dom']
        if dark:
            args.append('--force-dark-mode')
        if capture:
            args.append('--screenshot='+str(capture.resolve()))
        if test:
            args.append('--virtual-time-budget=1800')
        finished = sp.run(args+[path.as_uri()+'#'+route], cwd=root, timeout=60,
                          capture_output=True, text=True)
        check(finished.returncode == 0, finished.stderr[-650:])
        doc = finished.stdout
        check('<div id="error" role="alert" hidden=""></div>' in doc,
              'Page error '+doc.partition('id="error"')[2][:160])
        check('Simulation inputs ' in doc.partition('id="identity"')[2][:120], 'Page did not start')
        if test:
            status = doc.partition('<output id="test-result">')[2].partition('</output>')[0]
            check(status.startswith('PASS '), 'Interactions failed '+status[:450])
            print(width, 'dark' if dark else 'light', status)
        else:
            print(width, height, 'read back', route or 'motion', capture)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--browser', default='chromium')
    a.add_argument('--preview')
    a.add_argument('--route', default='')
    a.add_argument('--width', type=int, default=1340)
    a.add_argument('--height', type=int, default=970)
    a.add_argument('--dark', action='store_true')
    args = a.parse_args()
    if args.preview:
        dest = HERE/'out/review'
        dest.mkdir(parents=True, exist_ok=True)
        check(args.preview.isidentifier(), 'Use a single preview name')
        launch(args.width, args.height, args.dark, args.route, dest/(args.preview+'.png'),
               executable=args.browser)
    else:
        print(sp.check_output([args.browser, '--version'], text=True).strip())
        for w, d in [(1340, False), (736, True), (360, False), (320, True)]:
            launch(w, 960, d, test=True, executable=args.browser)
