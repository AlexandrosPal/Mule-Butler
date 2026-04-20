import re

from utils.file_utils import get_all_xml_files, get_project_structure_asset_file
from utils.module_utils import retrieve_module_namespace, get_saved_modules_namespaces, save_module_namespace
from utils.pom_utils import get_pom_file, get_pom_dependencies, get_pom_plugins
from utils.ui_utils import set_status_bar_message


def bump_pom_version(project_path, section):
    parsed_pom = get_pom_file(project_path, format="raw")

    pom_version_pattern = r"<project[\s\S]*?<version>([^<]+)<\/version>\s*<packaging>"
    pom_version_matches = [match for match in re.findall(pom_version_pattern, parsed_pom)]

    if pom_version_matches:
        pom_version_matches = pom_version_matches[0]

        pom_version = pom_version_matches \
            .replace("-SNAPSHOT", "") \
            .split(".")
        
        if section == "minor":
            pom_version[1] = str(int(pom_version[1]) + 1)
        elif section == "patch":
            pom_version[2] = str(int(pom_version[2]) + 1)
        pom_version = ".".join(pom_version)

        parsed_pom = parsed_pom.replace(pom_version_matches, pom_version)

        with open(f"{project_path}/pom.xml", "w") as pom_file:
            pom_file.write(parsed_pom)


def import_cloudhub_deployment_plugin(project_path):
    pom_file = get_pom_file(project_path, format="xml")
    existing_plugins, ns = get_pom_plugins(pom_file)
    mule_maven_plugin_artifact_id = "mule-maven-plugin"

    mule_maven_plugin = get_project_structure_asset_file("cloudhub-two-deployment-plugin.xml")

    existing_plugins_artifact_ids = [plugin.find("m:artifactId", ns).text for plugin in existing_plugins]

    parsed_pom = get_pom_file(project_path, format="raw")
    if mule_maven_plugin_artifact_id in existing_plugins_artifact_ids:
        mule_maven_plugin_pattern = r"<plugin>\s*<groupId>org\.mule\.tools\.maven<\/groupId>\s*<artifactId>mule-maven-plugin<\/artifactId>[\s\S]*?<\/plugin>"
        mule_maven_plugin_matches = [match for match in re.findall(mule_maven_plugin_pattern, parsed_pom)]

        if mule_maven_plugin_matches:
            mule_maven_plugin_matches = mule_maven_plugin_matches[0]
            parsed_pom = parsed_pom.replace(mule_maven_plugin_matches, mule_maven_plugin)

    else:
        parsed_pom = parsed_pom.replace("<plugins>", f"<plugins>\n            {mule_maven_plugin}")
    
    with open(f"{project_path}/pom.xml", "w") as pom_file:
        pom_file.write(parsed_pom)


def check_duplicate_dependencies(project_path):
    parsed_pom = get_pom_file(project_path, format="xml")

    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    dependency_elements = parsed_pom.findall("m:dependencies/m:dependency", ns)

    dependencies = []
    for dependency in dependency_elements:
        group_id = dependency.find("m:groupId", ns).text
        artifact_id = dependency.find("m:artifactId", ns).text
        version_elem = dependency.find("m:version", ns)
        version = version_elem.text if version_elem is not None else None

        dependencies.append((group_id, artifact_id, version))

    seen = set()
    duplicate_dependencies = set()

    for dependency in dependencies:
        if dependency in seen:
            duplicate_dependencies.add(dependency)
        else:
            seen.add(dependency)

    return duplicate_dependencies


def check_unused_modules(project_path):
    parsed_pom = get_pom_file(project_path, format="xml")

    saved_namespaces = get_saved_modules_namespaces()

    dependency_elements, ns = get_pom_dependencies(parsed_pom)

    module_namespaces = []
    module_information_to_ns_map = {}
    for dependency in dependency_elements:
        group_id = dependency.find("m:groupId", ns).text
        artifact_id = dependency.find("m:artifactId", ns).text
        version_elem = dependency.find("m:version", ns)
        version = version_elem.text if version_elem is not None else None

        if group_id == "com.mulesoft.connectors":
            saved_artifact_ids = list(map(lambda entry: entry["artifact_id"], saved_namespaces))

            if artifact_id not in saved_artifact_ids:
                module_namespace = retrieve_module_namespace(group_id, artifact_id, version)
                save_module_namespace(group_id, artifact_id, module_namespace)
            else:
                module_namespace = list(filter(lambda entry: entry["artifact_id"] == artifact_id, saved_namespaces))[0]["namespace"]
        
        elif group_id == "org.mule.modules":
            if "apikit" in artifact_id:
                module_namespace = "apikit"
        
        elif group_id == "org.mule.connectors":
            if "objectstore" not in artifact_id:
                module_namespace = artifact_id \
                    .replace("mule-", "") \
                    .replace("-connector", "")
            else:
                module_namespace = "os"
        else:
            continue

        module_namespaces.append(module_namespace)
        module_information_to_ns_map[module_namespace] = {
            "group_id": group_id,
            "artifact_id": artifact_id,
            "version": version
        }

    module_usage_tracker = {}
    for module in module_namespaces:
        if module is not None:
            module_usage_tracker[module] = 0

    xml_files = get_all_xml_files(project_path)
    for file in xml_files:
        with open(file, "r") as xml:
            parsed_xml = xml.read()

            for ns in module_namespaces:
                pattern = rf"<\w*:?{ns}[>\s:]"

                referenced_operations = [match for match in re.findall(pattern, parsed_xml)]
                if referenced_operations and ns in module_usage_tracker:
                    module_usage_tracker[ns] += 1

    unused_modules = list({module: count for module, count in module_usage_tracker.items() if count == 0}.keys())
    
    return unused_modules, module_information_to_ns_map


def action_check_duplicate_dependencies(self, project_path):
    duplicate_dependencies = check_duplicate_dependencies(project_path)

    if duplicate_dependencies:
        self.open_duplicate_dependencies_popup(duplicate_dependencies)
    else:
        set_status_bar_message(self, "All dependencies are unique")

def action_check_unused_modules(self, project_path):
    unused_modules, module_information_to_ns_map = check_unused_modules(project_path)

    if unused_modules:
        self.open_unused_modules_popup(unused_modules, module_information_to_ns_map)
    else:
        set_status_bar_message(self, "All modules are used")