"""Run local interaction checks in a temporary Chromium profile. Never open a real profile."""
import argparse
from pathlib import Path
import shutil
import subprocess as sp
import tempfile
from urllib.parse import quote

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
            script += """\nif(innerWidth!==WIDTH)document.getElementById('test-result').textContent=
                'Wrong CSS viewport '+innerWidth;""".replace('WIDTH',str(width))
            path.write_text(DEST.read_text().replace('</body>', '<script>'+script+'</script></body>'))
        # Headless Chrome may floor a top-level window at 500 CSS pixels.
        # Give the actual document a fixed-width viewport instead. Report
        # the child's assertions and on-screen width, even for plain previews.
        if width<500:
            content=path.read_text()
            payload="""<script>
            window.addEventListener('load',()=>{
                const status=document.getElementById('test-result');
                const problem=document.getElementById('error');
                parent.postMessage({
                    width:innerWidth,height:innerHeight,
                    running:document.getElementById('identity')?.textContent||'',
                    error:problem?.hidden?'':problem?.textContent||'Missing error signal',
                    result:status?.textContent||''
                },'*');
            });
            </script></body>"""
            child=root/'child.html'
            child.write_text(content.replace('</body>',payload))
            path=root/'viewport.html'
            path.write_text("""<!doctype html><html><head><meta charset="utf-8">
                <style>body{margin:0;background:#808080;overflow:hidden}iframe{border:0;display:block}</style>
                </head><body>
                <div id="error" role="alert">Waiting for viewport</div>
                <div hidden><span id="identity"></span><output id="test-result"></output></div>
                <script>
                addEventListener('message',e=>{
                  if(e.source!==document.querySelector('iframe').contentWindow)return;
                  const d=e.data, error=document.getElementById('error');
                  error.textContent=d.error||(d.width!==WIDTH||d.height!==HEIGHT?
                    'Wrong viewport '+d.width+' by '+d.height:'');
                  if(!error.textContent)error.hidden=true;
                  document.getElementById('identity').textContent=d.running;
                  document.getElementById('test-result').textContent=d.result;
                });
                </script>
                <iframe width="WIDTH" height="HEIGHT" src="child.html#ROUTE"></iframe>
                </body></html>""".replace('WIDTH',str(width)).replace('HEIGHT',str(height))
                     .replace('ROUTE',quote(route)))
        args = [exe, '--headless', '--no-first-run', '--no-default-browser-check',
                '--disable-background-networking', '--disable-sync', '--disable-component-update',
                '--disable-extensions', '--disable-gpu', '--disable-crash-reporter',
                '--disable-features=Translate', '--run-all-compositor-stages-before-draw', '--host-resolver-rules=MAP * ~NOTFOUND',
                '--user-data-dir='+str(root/'profile'), '--force-device-scale-factor=1',
                f'--window-size={width},{height}', '--dump-dom']
        if dark:
            args.append('--force-dark-mode')
        if capture:
            args.append('--screenshot='+str(capture.resolve()))
        if test or width<500:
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
