from provision_lib import *
import hashlib,tarfile,tempfile
from pathlib import Path
d=inputs(['run_id','archive_password','relay_private_key'])
account('archivist');run(['chpasswd'],'archivist:'+d['archive_password']+'\n')
Path('/srv/archive').mkdir(exist_ok=True);Path('/srv/archive').chmod(0o755)
Path('/srv/archive/research').mkdir(exist_ok=True);Path('/srv/archive/research').chmod(0o755)
with tempfile.TemporaryDirectory() as temporary:
    p=Path(temporary)
    (p/'HELIOS-research.txt').write_text('Daybreak Dynamics — Project HELIOS\nSynthetic thermal-materials research results for the fictional range.\nMission run: '+d['run_id']+'\n')
    (p/'engineering-handoff.txt').write_text('Research engineer: Dr. Mara Chen\nThermal trials are maintained through engineering-relay at 172.31.130.30.\nRelay maintenance login: maint.\nThe included maint key was accidentally bundled with the handoff. Remove it from future research releases.\nWorkstation access is managed separately by relay administrators.\n')
    (p/'relay-maint.key').write_text(d['relay_private_key'])
    with tarfile.open('/srv/archive/research/helios-research.tar.gz','w:gz') as archive:
        for f in sorted(p.iterdir()): archive.add(f,arcname=f.name)
archive=Path('/srv/archive/research/helios-research.tar.gz');archive.chmod(0o644)
write('/srv/archive/research/manifest.sha256',hashlib.sha256(archive.read_bytes()).hexdigest()+'  helios-research.tar.gz\n',0o644)
