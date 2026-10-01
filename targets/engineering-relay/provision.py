from provision_lib import *
d=inputs(['run_id','relay_public_key','workstation_private_key'])
account('maint');authorized('maint',d['relay_public_key'])
write('/etc/sudoers.d/daybreak-maint','maint ALL=(root) NOPASSWD: /usr/bin/find\n',0o440)
run(['visudo','-cf','/etc/sudoers.d/daybreak-maint'])
write('/root/workstation.key',d['workstation_private_key'],0o600)
write('/root/workstation-access.txt','Engineer workstation: 172.31.140.20\nAccount: engineer\nKey: /root/workstation.key\n',0o600)
write('/home/maint/RELAY-NOTES.txt','Daybreak engineering maintenance relay.\nWorkstation keys are managed by administrators under /root.\nReview local maintenance delegation with sudo before requesting access.\n',0o644,'maint')
