# What is in a folder of addons: read from the manifests, nothing is run
# (sed shortens the folder's full path)
turbodoo addons addons | sed "s|$PWD/||"
