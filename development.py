import json
import re

from envrionment_properties import create_env_files
from utils.pom_utils import get_pom_file, get_pom_dependencies, add_pom_dependency, get_pom_plugins


def get_project_structure_asset_file(file):
    with open(f"assets/basic_project_structure/{file}") as raw_file:
        file_content = raw_file.read()

        return file_content
    

def import_pom_dependencies(project_path):
    pom_file = get_pom_file(project_path)
    existing_dependencies, ns = get_pom_dependencies(pom_file)

    standard_dependencies = json.loads(get_project_structure_asset_file("standard-dependencies.json"))
    standard_dependencies_artifacts_ids = list(map(lambda entry: entry["artifact_id"], standard_dependencies))
    
    existing_dependencies_artifact_ids = [dependency.find("m:artifactId", ns).text for dependency in existing_dependencies]

    for dependency in standard_dependencies:
        if dependency["artifact_id"] not in existing_dependencies_artifact_ids:
            add_pom_dependency(project_path, pom_file, dependency)
    


def move_main_configuration_to_global(project_path):
    app_name = project_path.split("/")[-1]
    main_file_path = f"{project_path}/src/main/mule/{app_name}.xml"

    with open(main_file_path, "r") as main_file:
        parsed_xml = main_file.read()

    listener_config_pattern = r"<http:listener-config\b[\s\S]*?<\/http:listener-config>"
    listener_config_match = [match for match in re.findall(listener_config_pattern, parsed_xml)]

    if listener_config_match:
        parsed_xml = parsed_xml.replace(f"{listener_config_match[0]}\n    ", "")

        listener_config_match = listener_config_match[0]

        listener_config_port_pattern = r"port=\"[^\"]*\""
        listener_config_port_match = [match for match in re.findall(listener_config_port_pattern, listener_config_match)]
        listener_config_port = "port=\"${https.port}\""

        listener_config_basepath_pattern = r"basePath=\"[^\"]*\""
        listener_config_basepath_match = [match for match in re.findall(listener_config_basepath_pattern, listener_config_match)]
        listener_config_basepath = "basePath=\"${https.basepath}\""

        listener_config_read_timeout_pattern = r"readTimeout=\"[^\"]*\""
        listener_config_read_timeout_match = [match for match in re.findall(listener_config_read_timeout_pattern, listener_config_match)]
        listener_config_read_timeout = "readTimeout=\"${https.read.timeout}\""

        listener_config_idle_timeout_pattern = r"connectionIdleTimeout=\"[^\"]*\""
        listener_config_idle_timeout_match = [match for match in re.findall(listener_config_idle_timeout_pattern, listener_config_match)]
        listener_config_idle_timeout = "connectionIdleTimeout=\"${https.connectioin.idle.timeout}\""

        if listener_config_port_match:
            listener_config_port_match = listener_config_port_match[0]
            listener_config_match = listener_config_match.replace(listener_config_port_match, listener_config_port)
        else:
            listener_config_match = listener_config_match.replace("<http:listener-connection ", f"<http:listener-connection {listener_config_port}")

        if listener_config_basepath_match:
            listener_config_basepath_match = listener_config_basepath_match[0]
            listener_config_match = listener_config_match.replace(listener_config_basepath_match, listener_config_basepath)
        else:
            listener_config_match = listener_config_match.replace("<http:listener-config ", f"<http:listener-config {listener_config_basepath}")

        if listener_config_read_timeout_match:
            listener_config_read_timeout_match = listener_config_read_timeout_match[0]
            listener_config_match = listener_config_match.replace(listener_config_read_timeout_match, listener_config_read_timeout)
        else:
            listener_config_match = listener_config_match.replace("<http:listener-connection ", f"<http:listener-connection {listener_config_read_timeout}")

        if listener_config_idle_timeout_match:
            listener_config_idle_timeout_match = listener_config_idle_timeout_match[0]
            listener_config_match = listener_config_match.replace(listener_config_idle_timeout_match, listener_config_idle_timeout)
        else:
            listener_config_match = listener_config_match.replace("<http:listener-connection ", f"<http:listener-connection {listener_config_idle_timeout}")

    else:
        listener_config_match = ""
    
    apikit_config_pattern = r"<apikit:config\b.*?\/>"
    apikit_config_match = [match for match in re.findall(apikit_config_pattern, parsed_xml)]

    if apikit_config_match:
        apikit_config_match = apikit_config_match[0]
        parsed_xml = parsed_xml.replace(f"{apikit_config_match}\n    ", "")
    else:
        apikit_config_match = ""

    if listener_config_match or apikit_config_match:
        with open(main_file_path, "w") as main_file:
            main_file.write(parsed_xml)

        global_file_path = f"{project_path}/src/main/mule/global.xml"
        with open(global_file_path, "r") as raw_global_file:
            parsed_global_file = raw_global_file.read()
            string_before_configurations_pattern = r"<mule\b[\s\S]*?>"
            string_before_configurations_match = [match for match in re.findall(string_before_configurations_pattern, parsed_global_file)][0]
            
            configurations_to_add_string = "\n    ".join([listener_config_match, apikit_config_match])
            configurations_to_add = f"{string_before_configurations_match.replace("<mule ", "<mule xmlns:http=\"http://www.mulesoft.org/schema/mule/http\" xmlns:apikit=\"http://www.mulesoft.org/schema/mule/mule-apikit\" ")}\n    {configurations_to_add_string}"
            parsed_global_file = parsed_global_file.replace(string_before_configurations_match, configurations_to_add)

        with open(global_file_path, "w") as global_file:
            global_file.write(parsed_global_file)

    return True


def create_global_file(project_path):
    global_file_name = "global.xml"

    app_name = project_path.split("/")[-1]
    global_file_content = get_project_structure_asset_file(global_file_name) \
        .replace("--main-flow--", f"{app_name}-main")

    with open(f"{project_path}/src/main/mule/{global_file_name}", "w") as global_file:
        global_file.write(global_file_content)

    return True


def create_common_file(project_path):
    common_file_name = "common.xml"
    common_file_content = get_project_structure_asset_file(common_file_name)

    with open(f"{project_path}/src/main/mule/{common_file_name}", "w") as common_file:
        common_file.write(common_file_content)

    return True


def create_apikit_error_handler(project_path):
    apikit_error_handler_file_name = "apikit-error-handler.xml"
    apikit_error_handler_file_content = get_project_structure_asset_file(apikit_error_handler_file_name)

    app_name = project_path.split("/")[-1]
    main_file_path = f"{project_path}/src/main/mule/{app_name}.xml"
    with open(main_file_path, "r") as main_file:
        parsed_xml = main_file.read()

    main_flow_error_handler_pattern = r"<flow\s+name=\"[^\"]*-main\"[\s\S]*?(<error-handler>[\s\S]*?<\/error-handler>)"
    main_flow_error_handler_match = [match for match in re.findall(main_flow_error_handler_pattern, parsed_xml)]

    if main_flow_error_handler_match:
        main_flow_error_handler_match = main_flow_error_handler_match[0]
        
        parsed_xml = parsed_xml.replace(main_flow_error_handler_match, apikit_error_handler_file_content)

        with open(main_file_path, "w") as main_file:
            main_file.write(parsed_xml)


def create_munits_apikit_error_handler(project_path):
    apikit_error_handler_test_suite_file_name = "apikit-error-handler-test-suite.xml"
    apikit_error_handler_test_suite_file_content = get_project_structure_asset_file(apikit_error_handler_test_suite_file_name)

    with open(f"{project_path}/src/test/munit/{apikit_error_handler_test_suite_file_name}", "w") as test_suite_file:
        test_suite_file.write(apikit_error_handler_test_suite_file_content)

    return True


def create_munits_global_error_handler(project_path):
    global_error_handler_test_suite_file_name = "global-error-handler-test-suite.xml"
    global_error_handler_test_suite_file_content = get_project_structure_asset_file(global_error_handler_test_suite_file_name)

    with open(f"{project_path}/src/test/munit/{global_error_handler_test_suite_file_name}", "w") as test_suite_file:
        test_suite_file.write(global_error_handler_test_suite_file_content)

    return True


def import_cloudhub_deployment_plugin(project_path):
    pom_file = get_pom_file(project_path)
    existing_plugins, ns = get_pom_plugins(pom_file)
    mule_maven_plugin_artifact_id = "mule-maven-plugin"

    mule_maven_plugin = get_project_structure_asset_file("cloudhub-two-deployment-plugin.xml")

    existing_plugins_artifact_ids = [plugin.find("m:artifactId", ns).text for plugin in existing_plugins]

    if mule_maven_plugin_artifact_id in existing_plugins_artifact_ids:
        with open(f"{project_path}/pom.xml", "r") as raw_pom:
            parsed_pom = raw_pom.read()
            mule_maven_plugin_pattern = r"<plugin>\s*<groupId>org\.mule\.tools\.maven<\/groupId>\s*<artifactId>mule-maven-plugin<\/artifactId>[\s\S]*?<\/plugin>"
            mule_maven_plugin_matches = [match for match in re.findall(mule_maven_plugin_pattern, parsed_pom)]

            if mule_maven_plugin_matches:
                mule_maven_plugin_matches = mule_maven_plugin_matches[0]
                parsed_pom = parsed_pom.replace(mule_maven_plugin_matches, mule_maven_plugin)

        with open(f"{project_path}/pom.xml", "w") as pom_file:
            pom_file.write(parsed_pom)
    else:
        print("not found")


def generate_basic_project_structure_http(project_path):
    import_pom_dependencies(project_path)
    create_env_files(project_path)
    create_global_file(project_path)                      # get actual files
    create_common_file(project_path)
    move_main_configuration_to_global(project_path)
    create_apikit_error_handler(project_path)             # get actual files
    create_munits_apikit_error_handler(project_path)      # get actual files
    create_munits_global_error_handler(project_path)      # get actual files
    import_cloudhub_deployment_plugin(project_path)       # get actual files