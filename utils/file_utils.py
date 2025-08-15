import os
import re
import xml.etree.ElementTree as ET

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


def get_project_structure_asset_file(file):
    with open(f"assets/basic_project_structure/{file}") as raw_file:
        file_content = raw_file.read()

        return file_content