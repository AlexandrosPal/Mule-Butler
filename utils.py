import os
import re
import xml.etree.ElementTree as ET
import urllib.request
import json
import csv


def parse_xml(readlines_content):
    xml_string = "".join(readlines_content)

    prefixes = set(re.findall(r"\b(ns\d+):", xml_string))
    for prefix in prefixes:
        if f"xmlns:{prefix}=" not in xml_string:
            xml_string = xml_string.replace("<mule ", f'<mule xmlns:{prefix}="http://www.mulesoft.org/schema/mule/core" ', 1)

    root = ET.fromstring(xml_string)

    return root


def is_valid_mule_project(project_path):
    all_files = os.listdir(project_path)
    is_valid = ("pom.xml" in all_files)
    
    return is_valid


def get_all_xml_files(project_path):
    xml_files = [os.path.join(dp, f) for dp, dn, filenames in os.walk(f"{project_path}/src/main/mule") for f in filenames if os.path.splitext(f)[1] == '.xml']
    
    return xml_files


def get_pom_file(project_path):
    with open(f"{project_path}/pom.xml") as pom_file:
        xml_content = pom_file.readlines()

        parsed_xml = parse_xml(xml_content)

        return parsed_xml


def get_all_properties_files(project_path):
    all_resources = os.listdir(f"{project_path}/src/main/resources")

    all_files = {"local": [], "dev": [], "qa": [], "prod": []}
    if "local" in all_resources:
        all_files["local"] = os.listdir(f"{project_path}/src/main/resources/local")
    if "dev" in all_resources:
        all_files["dev"] = os.listdir(f"{project_path}/src/main/resources/dev")
    if "qa" in all_resources:
        all_files["qa"] = os.listdir(f"{project_path}/src/main/resources/qa")
    if "prod" in all_resources:
        all_files["prod"] = os.listdir(f"{project_path}/src/main/resources/prod")

    return all_files
    

def extract_all_properties(project_path):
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
                if "sec" in file:
                    properties[folder]["secure"].append(line.split("=")[0])
                else:
                    properties[folder]["public"].append(line.split("=")[0])
    
    return properties


def get_saved_modules_namespaces():
    with open("assets/modules-namespaces.csv") as raw_csv:
        parsed_csv = list(csv.DictReader(raw_csv, delimiter=","))
    
    return parsed_csv


def save_module_namespace(group_id, artifact_id, namespace):
    with open("assets/modules-namespaces.csv", "a", newline="") as raw_csv:
        csv_writer = csv.writer(raw_csv, delimiter=",")
        csv_writer.writerow([group_id, artifact_id, namespace])

    return True

def retrieve_module_namespace(group_id, artifact_id, version):
    if group_id != "com.mulesoft.connectors":
        return
    
    module_url = f"https://anypoint.mulesoft.com/exchange/api/v2/assets/{group_id}/{artifact_id}/asset"        
    with urllib.request.urlopen(module_url) as response:
        response = response.read().decode()
        parsed_response = json.loads(response)

        module_metadata_url = list(filter(lambda file: file["packaging"] == "json", parsed_response["files"]))[0]["downloadURL"]
        
        with urllib.request.urlopen(module_metadata_url) as response:
            response = response.read().decode()
            parsed_response = json.loads(response)

            module_namespace = parsed_response["xmlDsl"]["namespace"].split("/")[-1]
            
            return module_namespace
        
save_module_namespace("com.mulesoft.connectors","mule-azure-data-lake-storage-connector","azure-data-lake-storage")