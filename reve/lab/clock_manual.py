"""Verify the one ST manual exceeding the ordinary 50 MB acquisition cap."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import subprocess

from .sources import CACHED
from .records import check,digest

URL='https://www.st.com/resource/en/reference_manual/dm00314099-stm32h742-stm32h743-753-and-stm32h750-value-line-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf'
NAME='eh743rm.pdf'
SHA='672a9433d6602da224e5215f571beed2be0e683cb025526f4afe9db61c26b6a0'
LENGTH=66378901


def verify(file):
    check(file.is_file() and not file.is_symlink() and file.stat().st_size==LENGTH
          and digest(file)==SHA,'different or missing ST RM0433 Rev 9')


def run(fetch=False):
    dest=CACHED/NAME
    if fetch and not dest.exists():
        CACHED.mkdir(exist_ok=True,parents=True)
        with TemporaryDirectory(dir=CACHED) as tmp:
            path=Path(tmp)/NAME
            subprocess.run(['curl','-q','-fsS','--proto','=https','--max-filesize',str(LENGTH),
                     '--max-time','120',URL,'-o',str(path)],check=True)
            verify(path)
            dest.hardlink_to(path)
    verify(dest)
    print('ST RM0433 Rev 9',LENGTH,SHA)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--fetch',action='store_true')
    run(**vars(ap.parse_args()))
