import xml.etree.ElementTree as ET

from utils.file_utils import parse_xml


def get_pom_file(project_path, format="raw"):
    with open(f"{project_path}/pom.xml") as pom_file:
        if format == "xml":
            xml_content = pom_file.readlines()
            parsed_xml = parse_xml(xml_content)
            
            return parsed_xml
        
        if format == "raw":
            pom_content = pom_file.read()

            return pom_content
    

def get_pom_dependencies(pom_file):
    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    dependency_elements = pom_file.findall("m:dependencies/m:dependency", ns)

    return dependency_elements, ns

        
def add_pom_dependency(project_path, pom_file, new_dependency):
    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    ET.register_namespace('', "http://maven.apache.org/POM/4.0.0")

    dependencies_parent = pom_file.find("m:dependencies", ns)

    new_dependency_tag = ET.Element("dependency")

    group_id = ET.SubElement(new_dependency_tag, "groupId")
    group_id.text = new_dependency["group_id"]

    artifact_id = ET.SubElement(new_dependency_tag, "artifactId")
    artifact_id.text = new_dependency["artifact_id"]

    version = ET.SubElement(new_dependency_tag, "version")
    version.text = new_dependency["version"]
    
    if "classifier" in new_dependency and new_dependency["classifier"]:
        classifier = ET.SubElement(new_dependency_tag, "classifier")
        classifier.text = new_dependency["classifier"]

    if "scope" in new_dependency and new_dependency["scope"]:
        scope = ET.SubElement(new_dependency_tag, "scope")
        scope.text = new_dependency["scope"]

    dependencies_parent.append(new_dependency_tag)

    pom_path = f"{project_path}/pom.xml"
    ET.indent(pom_file, space="    ")
    reparsed_pom = ET.tostring(pom_file, encoding="utf-8", xml_declaration=True).decode("utf-8") \
        .replace("</modelVersion>", "</modelVersion>\n") \
        .replace("</packaging>", "</packaging>\n") \
        .replace("</name>", "</name>\n", 1) \
        .replace("</properties>", "</properties>\n") \
        .replace("</build>", "</build>\n") \
        .replace("</dependencies>", "</dependencies>\n") \
        .replace("</repositories>", "</repositories>\n") \
        .replace("</pluginRepositories>", "</pluginRepositories>\n") \
        .replace("</distributionManagement>", "</distributionManagement>\n")

    with open(pom_path, "w", encoding="utf-8") as file:
        file.write(reparsed_pom)


def get_pom_plugins(pom_file):
    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    plugin_elements = pom_file.findall("m:build/m:plugins/m:plugin", ns)
    
    return plugin_elements, ns


def add_pom_plugin(project_path, pom_file, new_plugin):
    ...