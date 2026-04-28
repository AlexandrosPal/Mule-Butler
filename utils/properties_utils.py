import os


def get_all_properties_files(project_path):
    all_resources = os.listdir(f"{project_path}/src/main/resources")

    all_files = {"local": [], "dev": [], "qa": [], "prod": []}
    if "local" in all_resources:
        all_files["local"] = os.listdir(f"{project_path}/src/main/resources/local")
    if "design" in all_resources:
        all_files["design"] = os.listdir(f"{project_path}/src/main/resources/design")
    if "dev" in all_resources:
        all_files["dev"] = os.listdir(f"{project_path}/src/main/resources/dev")
    if "qa" in all_resources:
        all_files["qa"] = os.listdir(f"{project_path}/src/main/resources/qa")
    if "test" in all_resources:
        all_files["test"] = os.listdir(f"{project_path}/src/main/resources/test")
    if "prod" in all_resources:
        all_files["prod"] = os.listdir(f"{project_path}/src/main/resources/prod")

    return all_files
    

def extract_all_properties(project_path, includeValues=False):
    all_files = get_all_properties_files(project_path)

    properties = {}       
    for folder, files in all_files.items():
        for file in files:
            if folder in properties:
                pass  
            else:
                properties[folder] = {}
                properties[folder]["public"] = []
                properties[folder]["secure"] = []

            with open(f"{project_path}/src/main/resources/{folder}/{file}", "r") as raw_file_content:
                file_content = raw_file_content.readlines()

            for line in file_content:
                if  line.startswith("#") or line == "\n":
                    continue

                if includeValues:
                    property_key, *value = line.split("=")
                    value = "=".join(value)
                    property = {property_key: value}
                else:
                    property = line.split("=")[0]

                if "sec" in file:
                    properties[folder]["secure"].append(property)
                else:
                    properties[folder]["public"].append(property)
    
    return properties