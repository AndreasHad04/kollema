"""small_net.py: the small net trained on these labels, ready for exam.py (python exam.py small_net.py). It is atlas-mini-h (Qualzz, MIT) with a decoder trained on this set:
clone github.com/Qualzz/atlas-mini-h and the dinovol folder of github.com/ScrollPrize/villa as its README says, put both on PYTHONPATH, needs a GPU. small_net.safetensors holds the decoder alone. The backbone is the DINOvol
checkpoint of the Vesuvius Challenge as it is published (scrollprize/g256_compassrope_qknorm_step_781000 on Hugging Face, 2.6 GB). It is read once from there and checked by its hash. Its page states no licence.
Another net from train.py: NET=my_net.safetensors python exam.py small_net.py"""
import hashlib
import os
from pathlib import Path

import model as M                                                         # model.py of atlas-mini-h
from huggingface_hub import hf_hub_download

SHA, NET = '63f87d6217e3fbb5534dd4d941ed2676ab6d5fe00b9dccbca5f682a5c6b1749b', []


def predict(ct):
    if not NET:
        h = hashlib.sha256()
        with open(hf_hub_download(M.BASE_REPO, M.BASE_FILE, revision=M.BASE_REVISION), 'rb') as f:
            while b := f.read(1 << 24):
                h.update(b)
        assert h.hexdigest() == SHA, 'the backbone on Hugging Face is not the one this net was trained with'
        NET.append(M.AtlasMiniH.from_pretrained(str(Path(__file__).resolve().parent / os.environ.get('NET', 'small_net.safetensors'))).cuda())
    return M.predict(NET[0], ct)[0]
