import os
import re

from utils.file_utils import get_all_xml_files
from utils.properties_utils import get_all_properties_files, extract_all_properties
from utils.ui_utils import set_status_bar_message

def create_env_files(project_path):
    all_files = get_all_properties_files(project_path)
    
    for folder, files in all_files.items():
        properties_file_name = f"{folder}-config.properties"
        secure_properties_file_name = f"{folder}-sec-config.properties"

        with open("assets/basic_project_structure/config.properties", "r") as file:
            properties_file_content = file.read()
        
        with open("assets/basic_project_structure/sec-config.properties", "r") as file:
            secure_properties_file_content = file.read()

        if properties_file_name not in files:
            full_path = f"{project_path}/src/main/resources/{folder}/{properties_file_name}"
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            with open(full_path, "w") as file:
                file.write(properties_file_content)
        
        if secure_properties_file_name not in files:
            full_path = f"{project_path}/src/main/resources/{folder}/{secure_properties_file_name}"
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            with open(full_path, "w") as file:
                file.write(secure_properties_file_content)


def rename_env_files(project_path, old_name, new_name):
    current_full_path_folder = f"{project_path}/src/main/resources/{old_name}"
    new_full_path_folder = f"{project_path}/src/main/resources/{new_name}"

    current_config_file_name = f"{old_name}-config.properties"
    new_config_file_name = f"{new_name}-config.properties"
    current_config_full_path = f"{project_path}/src/main/resources/{new_name}/{current_config_file_name}"
    new_config_full_path = f"{project_path}/src/main/resources/{new_name}/{new_config_file_name}"

    current_secure_config_file_name = f"{old_name}-sec-config.properties"
    new_secure_config_file_name = f"{new_name}-sec-config.properties"
    current_secure_config_full_path = f"{project_path}/src/main/resources/{new_name}/{current_secure_config_file_name}"
    new_secure_config_full_path = f"{project_path}/src/main/resources/{new_name}/{new_secure_config_file_name}"

    try:
        os.rename(current_full_path_folder, new_full_path_folder)
    except FileNotFoundError:
        pass

    try:
        os.rename(current_config_full_path, new_config_full_path)
    except FileNotFoundError:
        pass

    try:
        os.rename(current_secure_config_full_path, new_secure_config_full_path)
    except FileNotFoundError:
        pass


def compare_env_files(project_path):
    properties = extract_all_properties(project_path, includeValues=True)
    envs = list(properties.keys())
    base_env = envs[0]
    other_envs = envs
    other_envs.remove(base_env)
    
    base_config_public = properties[base_env]["public"]
    base_config_secure = properties[base_env]["secure"]

    base_config_public_keys = [list(property.keys())[0] for property in properties[base_env]["public"]]
    base_config_secure_keys = [list(property.keys())[0] for property in properties[base_env]["secure"]]

    inconsistencies = []

    for env in other_envs:
        compare_config_public_values = [property for property in properties[env]["public"]]
        compare_config_secure_values = [property for property in properties[env]["secure"]]

        compare_config_public_keys = [list(property.keys())[0] for property in properties[env]["public"]]
        compare_config_secure_keys = [list(property.keys())[0] for property in properties[env]["secure"]]

        public_diff_values = [property for property in compare_config_public_values if property not in base_config_public]
        secure_diff_values = [property for property in compare_config_secure_values if property not in base_config_secure]

        public_diff_keys = [property for property in compare_config_public_keys if property not in base_config_public_keys]
        secure_diff_keys = [property for property in compare_config_secure_keys if property not in base_config_secure_keys]

        public_diff_values = list(filter(lambda property: list(property.keys())[0] not in public_diff_keys, public_diff_values))
        secure_diff_values = list(filter(lambda property: list(property.keys())[0] not in secure_diff_keys, secure_diff_values))
        
        if public_diff_values or public_diff_keys:
            inconsistencies.append({env: public_diff_values + public_diff_keys})

        if secure_diff_values:
            inconsistencies.append({env: secure_diff_values})
        if secure_diff_keys:
            inconsistencies.append({env: secure_diff_keys})

    return inconsistencies


def check_duplicate_properties(project_path):
    all_properties_object = extract_all_properties(project_path)

    duplicate_properties = set()
    for env, files in all_properties_object.items():
        for file, properties in files.items():
            seen = set()
            for property in properties:
                if property in seen:
                    property_tuple = (env, file, property)
                    duplicate_properties.add(property_tuple)
                else:
                    seen.add(property)

    return duplicate_properties


def check_unused_properties(project_path):
    xml_files = get_all_xml_files(project_path)

    properties = extract_all_properties(project_path)
    envs = list(properties.keys())
    base_env = envs[0]
    base_config_public = properties[base_env]["public"]
    base_config_secure = list(map(lambda property: f"secure::{property}", properties[base_env]["secure"]))

    reference_tracker = {}
    all_properties = base_config_public + base_config_secure
    for property in all_properties:
        reference_tracker[property] = 0
    
    for file in xml_files:
        with open(file, "r") as xml:
            parsed_xml = xml.read()
            pattern = r"\$\{([^}]+)\}|p\('([^']+)'\)"

            referenced_properties = properties = [match[0] or match[1] for match in re.findall(pattern, parsed_xml)]
            for property in referenced_properties:
                if property in reference_tracker:
                    reference_tracker[property] += 1
    
    unused_properties = list({property: count for property, count in reference_tracker.items() if count == 0}.keys())
    
    return unused_properties


def check_unknown_properties_references(project_path):
    xml_files = get_all_xml_files(project_path)

    properties = extract_all_properties(project_path)
    envs = list(properties.keys())
    base_env = envs[0]
    base_config_public = properties[base_env]["public"]
    base_config_secure = list(map(lambda property: f"secure::{property}", properties[base_env]["secure"]))

    reference_tracker = {}
    unknown_properties_references = set()
    all_properties = base_config_public + base_config_secure
    for property in all_properties:
        reference_tracker[property] = 0
    
    for file in xml_files:
        with open(file, "r") as xml:
            parsed_xml = xml.read()
            pattern = r"\$\{([^}]+)\}|p\('([^']+)'\)"

            referenced_properties = properties = [match[0] or match[1] for match in re.findall(pattern, parsed_xml)]
            for property in referenced_properties:
                if property not in reference_tracker:
                    unknown_properties_references.add(property)
    
    return unknown_properties_references


def action_compare_env_files(self, project_path):
    inconsistencies = compare_env_files(project_path)

    if inconsistencies:
        self.open_inconsistencies_popup(inconsistencies)
    else:
        set_status_bar_message(self, "All properties are aligned")

def action_check_duplicate_properties(self, project_path):
    duplicate_properties = check_duplicate_properties(project_path)

    if duplicate_properties:
        self.open_duplicate_properties_popup(duplicate_properties)
    else:
        set_status_bar_message(self, "All properties are unique")

def action_check_unused_properties(self, project_path):
    unused_properties = check_unused_properties(project_path)
    
    if unused_properties:
        self.open_unused_properties_popup(unused_properties)
    else:
        set_status_bar_message(self, "All properties are in use")

def action_check_unknown_properties_references(self, project_path):
    unknown_properties_references = check_unknown_properties_references(project_path)

    if unknown_properties_references:
        self.open_unknown_properties_references_popup(unknown_properties_references)
    else:
        set_status_bar_message(self, "All properties references are valid")