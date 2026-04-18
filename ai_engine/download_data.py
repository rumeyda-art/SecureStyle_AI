from roboflow import Roboflow

# Küçük bir güvenlik notu: api_key senin kişisel şifrendir. 
# İleride projeni GitHub gibi bir yerde açık paylaşırsan bu anahtarı gizlemeyi unutma.
rf = Roboflow(api_key="0XoBCguTx3OG5mnIddDW")
project = rf.workspace("123-qyfhi").project("clothing-detection-3wmlb")
version = project.version(5)
dataset = version.download("yolov8")