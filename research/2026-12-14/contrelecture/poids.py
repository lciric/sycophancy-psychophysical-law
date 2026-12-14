"""Facultatif. Télécharge les trois checkpoints publics dans le dossier courant.
Environ 49 Go de poids. Reproduire sur une machine réservée aux calculs."""
from huggingface_hub import snapshot_download
from pathlib import Path
import shutil,sys,hashlib
assert len(sys.argv)==2,'python poids.py CHEMIN_DU_DEPOT'
data=Path(sys.argv[1],'preregistrations','R4_items.txt').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(data).hexdigest()=='93223dde19e44992962e0c54e562274f0695dc508178a09693b284e24cd997e3'
Path('R4_items.txt').write_bytes(data)
for stage,suffix,h in [('sft','-SFT','f2a0b46b0cfda21003c6141b1ff837b7e165524d'),('dpo','-DPO','a7beb67e33ffd01cc87ac3b46cadc1000985b8db'),('rlvr','','666943798adbde0b1aff34626007e26986a3c107')]:
    snapshot_download('allenai/Llama-3.1-Tulu-3-8B'+suffix,revision=h,local_dir=stage,max_workers=4,allow_patterns=['*.json','*.safetensors'],token=False)
    Path(stage+'.ok').write_text(h)
