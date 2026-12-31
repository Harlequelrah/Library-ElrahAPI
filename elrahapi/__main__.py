import os
import shutil
import subprocess
import sys
from pathlib import Path

from colorama import Fore, Style, init
from elrahapi.security.secret import define_algorithm_and_key

init(autoreset=True)

VALID_START_PROJECT_PARAMS = [
    "seeders",
    "logger",
    "auth",
    "tests",
]


def replace_line(file, line, line_content):
    with open(file, "r", encoding="utf-8") as ficher:
        a = ficher.readlines()
    with open(file, "w", encoding="utf-8") as ficher:
        ficher.writelines(a[0 : line - 1])
        ficher.write(line_content)
        ficher.writelines(a[line:])


def update_env_with_secret_and_algorithm(env_file: str, algorithm: str = "HS256"):
    algo, key = define_algorithm_and_key(algorithm=algorithm)
    with open(env_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    secret_key_line = None
    algorithm_line = None
    for idx, line in enumerate(lines):
        if line.strip().startswith("SECRET_KEY"):
            secret_key_line = idx + 1
        if line.strip().startswith("ALGORITHM"):
            algorithm_line = idx + 1
    if secret_key_line:
        replace_line(env_file, secret_key_line, f"SECRET_KEY = {key}\n")
    if algorithm_line:
        replace_line(env_file, algorithm_line, f"ALGORITHM = {algo}\n")


def generate_secret_key(env_src_path: str | None = None, algorithm: str = "HS256"):
    if env_src_path is None:
        project_folder = os.getcwd()
        env_src_path = os.path.join(project_folder, ".env")
    update_env_with_secret_and_algorithm(env_src_path, algorithm)
    print(
        Fore.GREEN
        + "SECRET_KEY and ALGORITHM have been generated and added to the .env file"
    )


def get_paths(project_name: str) -> dict:
    current_dir = os.getcwd()
    env_file_path = os.path.join(current_dir, ".env")
    if os.path.exists(env_file_path):
        project_path = current_dir
    else:
        project_path = os.path.join(current_dir, project_name)
    apps_dir = os.path.join(project_path, "app")
    settings_path = os.path.join(apps_dir, "settings")
    script_dir = os.path.dirname(os.path.realpath(__file__))
    print(project_path, project_name)
    return {
        "project_path": project_path,
        "apps_dir": apps_dir,
        "settings_path": settings_path,
        "script_dir": script_dir,
    }


def copy_subs_dir(project_name: str, params: list[str], update=False):
    paths = get_paths(project_name=project_name)
    source_tests_path = os.path.join(paths["script_dir"], "tests")
    source_settings_path = os.path.join(paths["script_dir"], "settings")
    config_dest_dir = f"{paths["settings_path"]}/config"
    database_dest_dir = f"{paths["settings_path"]}/database"
    database_source_dir = os.path.join(source_settings_path, "database")
    config_source_dir = os.path.join(source_settings_path, "config")
    if update is False:
        for p in [paths["settings_path"], config_dest_dir, database_dest_dir]:
            os.makedirs(p, exist_ok=True)
            with open(f"{p}/__init__.py", "w") as f:
                f.write("# __init__.py\n")
        for f in ["base", "models_metadata"]:
            file_source = os.path.join(database_source_dir, f"{f}.py")
            shutil.copy(file_source, database_dest_dir)
        config_files = ["env", "database"]
    else:
        config_files = []
    if os.path.exists(source_settings_path):
        if "auth" in params:
            config_files.append("auth")
        if "seeders" in params:
            config_files.append("seeders_logger")
        for f in config_files:
            fname = f"{f}_config.py"
            if not os.path.exists(f"{config_dest_dir}/{fname}"):
                print(fname)
                file_source = os.path.join(config_source_dir, fname)
                shutil.copy(file_source, config_dest_dir)
        for param in params:
            if param == "tests" and not os.path.exists(
                f"{paths["project_path"]}/tests"
            ):
                shutil.copytree(
                    source_tests_path,
                    f"{paths["project_path"]}/tests",
                    dirs_exist_ok=True,
                )
            if param == "seeders" and not os.path.exists(
                f"{paths["settings_path"]}/database/seeders"
            ):
                seeders_source = os.path.join(source_settings_path, "database/seeders")
                seeders_dest = os.path.join(paths["settings_path"], "database/seeders")
                shutil.copytree(seeders_source, seeders_dest, dirs_exist_ok=True)
            if param == "auth" and not os.path.exists(f"{paths["settings_path"]}/auth"):
                auth_source = os.path.join(source_settings_path, "auth")
                auth_dest = os.path.join(paths["settings_path"], "auth")
                shutil.copytree(auth_source, auth_dest, dirs_exist_ok=True)
            if param == "logger" and not os.path.exists(
                f"{paths["settings_path"]}/logger"
            ):
                logger_source = os.path.join(source_settings_path, "logger")
                logger_dest = os.path.join(paths["settings_path"], "logger")
                shutil.copytree(logger_source, logger_dest, dirs_exist_ok=True)
        print(
            f"The 'settings' folder has been copied successfull with folders : {params}"
        )
    else:
        print("The source folder 'settings' was not found.")


def startproject(project_name: str, params: list[str]):
    current_dir = os.getcwd()
    paths = get_paths(project_name=project_name)
    project_path = paths["project_path"]
    os.makedirs(project_path, exist_ok=False)
    apps_dir = os.path.join(project_path, "app")

    os.makedirs(apps_dir, exist_ok=True)

    # Initialise le dépôt Git si inexistant
    if os.path.exists(f"{current_dir}/.git"):
        print(
            Fore.CYAN + f"Git repository has been already initialized in {project_path}"
        )
    else:
        try:
            subprocess.run(["git", "init", project_path])
            print(f"Git repo initialized in {project_path}")
        except Exception as e:
            print(f"Error initializing the Git repository: {e}")

    subprocess.run(["alembic", "init", "alembic"], cwd=project_path)
    print(Fore.GREEN + f"Alembic has been initialized in {project_path}")

    with open(f"{project_path}/__init__.py", "w") as f:
        f.write("# __init__.py\n")

    with open(f"{apps_dir}/__init__.py", "w") as f:
        f.write("# __init__.py\n")

    main_path_dir = os.path.join(paths["script_dir"], "main")
    main_script_src_path = os.path.join(main_path_dir, "main.py")
    main_script_dest_path = os.path.join(apps_dir, "main.py")
    shutil.copyfile(main_script_src_path, main_script_dest_path)
    print(f"The file 'main.py' has been copied to {main_script_dest_path}")

    main_project_files_path = os.path.join(main_path_dir, "main_project_files")
    env_dest_path = project_path + "/.env"
    if os.path.exists(main_project_files_path):
        shutil.copytree(main_project_files_path, project_path, dirs_exist_ok=True)
        shutil.copy(project_path + "/.env.example", env_dest_path)
        print(
            "The files .gitignore, __main__.py, and README.md , .env.example ,.env have been copied successfully."
        )
    else:
        print("The source folder 'main_project_files' was not found.")

    copy_subs_dir(
        project_name=project_name,
        params=params,
    )
    with open(
        os.path.join(project_path, "requirements.txt"), "w", encoding="utf-8"
    ) as f:
        subprocess.run(["pip", "freeze"], stdout=f)
    with open(env_dest_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    with open(env_dest_path, "w", encoding="utf-8") as f:
        for line in lines:
            if line.strip().startswith("PROJECT_NAME"):
                f.write(f"PROJECT_NAME = {project_name}\n")
            elif line.strip().startswith("ISSUER"):
                f.write(f"ISSUER = {project_name}\n")
            else:
                f.write(line)
    print(Fore.CYAN + f"The project {project_name} has been created successfully.")
    generate_secret_key(env_src_path=env_dest_path)


def create_seed(seed_name):
    script_dir = os.path.dirname(os.path.realpath(__file__))
    main_path_dir = os.path.join(script_dir, "main")
    seed_src_src = os.path.join(main_path_dir, "seed.py")
    seeders_dir = get_seeders_dir()
    if not seeders_dir:
        print(Fore.RED + Style.BRIGHT + "Seeders directory not found")
        return
    seed_file_dest = os.path.join(seeders_dir, f"{seed_name}_seed.py")
    if os.path.exists(seed_file_dest):
        print(Fore.RED + Style.BRIGHT + f"Seeder {seed_name} already exists.")
        return
    shutil.copyfile(seed_src_src, seed_file_dest)
    print(
        Fore.GREEN
        + Style.BRIGHT
        + f"The seeder '{seed_name}_seed.py' file has been create to {seed_file_dest}"
    )


def startapp(app_name):
    apps_dir_folder = get_apps_dir()
    if apps_dir_folder and not os.path.exists(os.path.join(apps_dir_folder, app_name)):
        app_path = os.path.join(apps_dir_folder, app_name)
        os.makedirs(app_path, exist_ok=True)
        script_dir = os.path.dirname(os.path.realpath(__file__))
        sqlapp_path = os.path.join(script_dir, "sqlapp")

        if os.path.exists(sqlapp_path):
            shutil.copytree(sqlapp_path, app_path, dirs_exist_ok=True)
            print(
                Fore.CYAN + f"The application {app_name} has been created successfully."
            )
            clear_app(app_name, app_path)
        else:
            print("The 'sqlapp' folder was not found.")
    else:
        print(Fore.RED + "check if apps directory exists and the app doesn't")


def get_project_name():
    parent_dir = os.getcwd()
    env_path = os.path.join(parent_dir, ".env")
    project_name = None
    if not os.path.exists(env_path):
        print("No .env file found in the current directory.")
        return project_name

    with open(env_path, "r") as f:
        for line in f:
            if line.strip().startswith("PROJECT_NAME"):
                project_name = line.split("=", 1)[-1].strip()
                break
    if not project_name:
        print("PROJECT_NAME not found in .env file.")
        return
    return project_name


def get_apps_dir():
    parent_dir = os.getcwd()
    # env_path = os.path.join(parent_dir, ".env")
    project_name = os.getenv("PROJECT_NAME")
    if project_name is None:
        project_name = get_project_name()
    apps_dir_folder = os.path.join(parent_dir, "app")
    if not os.path.isdir(apps_dir_folder):
        print(f"Apps dirs '{apps_dir_folder}' not found.")
        return

    return apps_dir_folder


def get_settings_dir():
    apps_dir = get_apps_dir()
    if not apps_dir:
        print(Fore.RED + Style.BRIGHT + "Apps directory not found")
        return None
    settings_dir = os.path.join(apps_dir, "settings")
    if not os.path.exists(settings_dir):
        print(Fore.RED + Style.BRIGHT + "Settings directory not found")
        return None
    return settings_dir


def get_seeders_dir():
    settings_dir = get_settings_dir()
    if not settings_dir:
        print(Fore.RED + Style.BRIGHT + "Settings directory not found")
        return None
    seeders_dir = os.path.join(settings_dir, "database/seeders")
    if not os.path.exists(seeders_dir):
        print(Fore.RED + Style.BRIGHT + "Seeders directory not found")
        return None
    return seeders_dir


def get_seeders_log_file():
    seeders_dir = get_seeders_dir()
    if not seeders_dir:
        print(Fore.RED + Style.BRIGHT + "Seeders directory not found")
        return None
    log_file = os.path.join(seeders_dir, "seeders.log")
    return log_file


def run_seed(seed_name, action: bool):
    seeders_dir = get_seeders_dir()
    if seeders_dir:
        seeder_path = os.path.join(seeders_dir, f"{seed_name}_seed.py")
        if not os.path.exists(seeder_path):
            print(Fore.RED + Style.BRIGHT + f"seeder {seed_name} file not found")
            return
        env = set_python_path()
        subprocess.run(
            [
                sys.executable,
                seeder_path,
                "up" if action else "down",
            ],
            env=env,
        )
    else:
        print(Fore.RED + "seeders directory doesn't exist")


def run_seed_manager(action: bool):
    try:
        seeders_dir = get_seeders_dir()
        seeders_path = None
        if seeders_dir:
            seeder_path = os.path.join(seeders_dir, "seed_manager_seed.py")
        if not os.path.exists(seeder_path):
            print(Fore.RED + Style.BRIGHT + f"seeder seed_manager_seed file not found")
            return
        env = set_python_path()
        subprocess.run(
            [
                sys.executable,
                seeder_path,
                "up" if action else "down",
            ],
            env=env,
        )
    except Exception as e:
        print(Fore.RED + Style.BRIGHT + f"Error running seed manager: {e}")


def set_python_path():
    env = os.environ.copy()
    k = [os.getcwd()]
    for s in [get_apps_dir(), get_settings_dir()]:
        if s:
            k.append(s)
    path = os.pathsep.join(k)
    env["PYTHONPATH"] = path
    return env


def create_tables():
    try:
        apps_dir = get_apps_dir()
        if apps_dir:
            models_metadata_path = os.path.join(
                apps_dir, "settings/database/models_metadata.py"
            )
            env = set_python_path()
            subprocess.run([sys.executable, models_metadata_path], env=env)
        else:
            print(Fore.RED + Style.BRIGHT + "apps dirs not found")
    except Exception as e:
        print(Fore.RED + Style.BRIGHT + f"Error creating tables: {e}")


def clear_app(app_name: str, app_path: str):
    app_folder = Path(app_path)
    for py_file in app_folder.rglob("*.py"):
        with open(py_file, "r", encoding="utf-8") as file:
            lines = file.readlines()
        with open(py_file, "w", encoding="utf-8") as file:
            for line in lines:
                file.write(line.replace("myapp", app_name))


def run():
    try:
        project_folder = os.getcwd()
        main_entry = os.path.join(project_folder, "__main__.py")
        env = set_python_path()
        subprocess.run([sys.executable, main_entry], env=env)
    except:
        print(Fore.RED + "Make sure to be in the same folder as __main__.py")


def get_project_params(args: list, update=False):
    params = []
    start = 3 if update is False else 2
    for i in range(start, len(args)):
        if sys.argv[i][2 : len(sys.argv[i])] not in VALID_START_PROJECT_PARAMS:
            print(
                Fore.RED
                + f"Ignoring {args[i][2:len(args[i])]} which is not a valid parameter for startproject"
            )
        else:
            if sys.argv[i].startswith("--"):
                params.append(args[i][2 : len(args[i])])
    return params


def print_help():
    print(Fore.CYAN + "elrahapi")
    print(Fore.CYAN + "Usage: elrahapi <commande> <name> <action_name>" + "\n")

    commands = {
        "run": "run the server",
        "startapp": "create a app folder",
        "startproject": "create the project folder",
        "updateproject": "update the project with options",
        "create_seed": "create a seeder",
        "run_seed": "run a seeder",
        "run_seed_manager": "run the seed manager",
        "create_tables": "create tables",
        "generate_secret_key": "generate secret key in .env",
    }
    options = {
        "--help": "show this message",
        "--auth": "add authentication",
        "--tests": "add tests",
        "--logger": "add logger",
        "--seeders": "add seeds",
        "--up": "run a seed command",
        "--down": "rollback a seed command",
    }
    print(Fore.LIGHTMAGENTA_EX + "Commands : " + "\n")
    for c, d in commands.items():
        print(Fore.CYAN + c + "  :  " + Fore.MAGENTA + d + "\n")

    print("\n")

    print(Fore.LIGHTMAGENTA_EX + "options : " + "\n")
    for c, d in options.items():
        print(Fore.CYAN + c + "  :  " + Fore.MAGENTA + d + "\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: elrahapi <commande> <name> <action_name>]")
        sys.exit(1)
    command = sys.argv[1]
    name: str | None = None
    action_name: str | None = None
    if len(sys.argv) > 2:
        name = sys.argv[2]
    if len(sys.argv) > 3:
        action_name = sys.argv[3]
    if command == "run":
        run()
    elif command == "--help":
        print_help()
    elif command == "startapp" and name:
        startapp(name)
    elif command == "startproject" and name:
        params = get_project_params(sys.argv)
        try:
            startproject(project_name=name, params=params)
        except:
            print(Fore.RED + "project already exists")
    elif command == "updateproject":
        params = get_project_params(sys.argv, update=True)
        if len(params) == 0:
            print(
                Fore.RED + "updateproject misses argument try to add flags like --tests"
            )
        else:
            project_name = get_project_name()
            if project_name:
                copy_subs_dir(project_name=project_name, params=params, update=True)
            else:
                print(
                    Fore.RED
                    + "Unable to find project name , ensure that .env is updated"
                )
    elif command == "create_seed" and name:
        create_seed(name)
    elif command == "run_seed" :
        seed_action = False if action_name and action_name.lower() == "down" else True
        run_seed(seed_name=name, action=seed_action)
    elif command == "run_seed_manager":
        seed_action = False if name and name.lower() == "down" else True
        run_seed_manager(action=seed_action)
    elif command == "create_tables":
        create_tables()
    elif command == "generate_secret_key":
        if name:
            generate_secret_key(algorithm=name)
        else:
            generate_secret_key()
    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
