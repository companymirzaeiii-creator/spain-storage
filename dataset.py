from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from zipfile import ZipFile

SOURCE = "nicholasjhana/energy-consumption-generation-prices-and-weather"
DIGEST = "5448bc8906e5bc73a7c1b9ab92eadab82508b4c350cec30419a5745cda848c31"


def dataset():
    path = Path(__file__).with_name("data.zip")
    if not path.exists():
        with urlopen("https://api.kaggle.com/v1/datasets/download/" + SOURCE, timeout=90) as response:
            data = response.read()
        if sha256(data).hexdigest() != DIGEST:
            raise ValueError("Kaggle archive changed. Check the dataset version.")
        path.write_bytes(data)
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected local archive")
    return ZipFile(path)
