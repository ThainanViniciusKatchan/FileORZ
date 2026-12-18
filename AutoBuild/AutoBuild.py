import os
import sys
import subprocess
import io
import shutil
import json
import stat
from time import sleep

# Força o encoding do stdout para utf-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Adiciona o caminho raiz ao sys.path para importar utils
BASE_DIR_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_DIR = str(BASE_DIR_)
sys.path.insert(0, BASE_DIR)

from utils.RsaCryptography import generate_keys, sign_file, verify_file

# Pasta de saída para as builds
OUTPUT_DIR = "FileORZ"


def handle_remove_readonly(fucti, path, exc):
    """Trata erros de permissão ao remover arquivos (especialmente no Windows)."""
    excvalue = exc[1]
    if (
        fucti in (os.rmdir, os.remove, os.unlink)
        and getattr(excvalue, "errno", None) == 13
    ):  # Access Denied
        os.chmod(path, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)  # 0777
        fucti(path)
    else:
        raise


def matar_processos():
    print("\nEncerrando processos que possam bloquear arquivos...")
    processos = ["FileORZ.exe", "FL_ORZ.exe", "index.exe", "FileORZ.bin"]
    for proc in processos:
        try:
            # Tenta encerrar o processo silenciosamente
            subprocess.run(
                ["taskkill", "/F", "/IM", proc, "/T"],
                capture_output=True,
                text=True,
                check=False,
            )
        except ValueError:
            pass
    sleep(1)


def limpar_builds_anteriores():
    print("\nLimpando builds anteriores...")
    deletar_dados = [
        "build",
        OUTPUT_DIR,
        "__pycache__",
        "index.build",
        "index.dist",
        "FileORZ.build",
        "FileORZ.dist",
        "FL_ORZ.build",
        "FL_ORZ.dist",
    ]

    for dado in deletar_dados:
        caminho = os.path.join(BASE_DIR, dado)
        if not os.path.exists(caminho):
            continue
        try:
            if os.path.isdir(caminho):
                shutil.rmtree(caminho, onerror=handle_remove_readonly)
            else:
                os.remove(caminho)
            print(f"  [OK] {dado} removido")
        except Exception as Error:
            print(f"  [AVISO] Não foi possível remover {dado}: {Error}")


def criar_pasta_build():
    print("\nCriando estrutura de pastas...")
    output_path = os.path.join(BASE_DIR, OUTPUT_DIR)
    dist_path = os.path.join(output_path, "dist")
    os.makedirs(output_path, exist_ok=True)
    os.makedirs(dist_path, exist_ok=True)
    print(f"  [OK] Estrutura {OUTPUT_DIR}/ e {OUTPUT_DIR}/dist/ criada")


def compilar_organizador():
    print("\nCompilando o organizador (FileORZ.py) com Nuitka...")
    os.chdir(BASE_DIR)
    dist_path = os.path.join(OUTPUT_DIR, "dist")

    comando = [
        sys.executable,
        "-m",
        "nuitka",
        "--standalone",
        "--windows-console-mode=disable",
        f"--output-dir={dist_path}",
        "--output-filename=FileORZ.exe",
        "--windows-icon-from-ico=ui/icon/IconApp.ico",
        "--assume-yes-for-downloads",
        "--show-progress",
        "--show-memory",
        "--enable-plugin=tk-inter",
        "--include-package=utils",
        "--include-package=AdvancedAlg",
        "--include-package=pypdf",
        "FileORZ.py",
    ]

    print(f"Executando: {' '.join(comando)}")
    # Usamos shell=True no Windows às vezes ajuda com o PATH do compilador
    result = subprocess.run(comando, capture_output=False, text=True)

    if result.returncode == 0:
        print("  [OK] Organizador compilado com sucesso")
        sleep(2)
        return True
    else:
        print("  [ERRO] Falha ao compilar organizador")
        raise RuntimeError("Falha na compilação do organizador com Nuitka")


def compilar_ui():
    print("\nCompilando a UI (index.py) com Nuitka...")
    os.chdir(BASE_DIR)

    comando = [
        sys.executable,
        "-m",
        "nuitka",
        "--standalone",
        "--windows-console-mode=disable",
        f"--output-dir={OUTPUT_DIR}",
        "--output-filename=FL_ORZ.exe",
        "--windows-icon-from-ico=ui/icon/IconApp.ico",
        "--enable-plugin=tk-inter",
        "--include-package=customtkinter",
        "--include-package=PIL",
        "--include-package=darkdetect",
        "--include-package=utils",
        "--include-data-dir=ui=ui",
        "--assume-yes-for-downloads",
        "--show-progress",
        "--show-memory",
        "ui/index.py",
    ]

    print(f"Executando: {' '.join(comando)}")
    result = subprocess.run(comando, capture_output=False, text=True)

    if result.returncode == 0:
        print("  [OK] UI compilada com sucesso")
        sleep(2)
        return True
    else:
        print("  [ERRO] Falha ao compilar UI")
        raise RuntimeError("Falha na compilação da UI com Nuitka")


def reorganizar_estrutura():
    print("\nReorganizando estrutura de arquivos...")
    output_path = os.path.join(BASE_DIR, OUTPUT_DIR)

    # 1. Reorganizar index.dist (UI) -> Mover para a raiz de FileORZ/
    index_dist = os.path.join(output_path, "index.dist")
    if os.path.exists(index_dist):
        print(f"  Movendo arquivos de index.dist/ para {OUTPUT_DIR}/")
        for item in os.listdir(index_dist):
            origem = os.path.join(index_dist, item)
            destino = os.path.join(output_path, item)

            if os.path.exists(destino):
                try:
                    if os.path.isdir(destino):
                        shutil.rmtree(destino, onerror=handle_remove_readonly)
                    else:
                        os.remove(destino)
                except Exception as Error:
                    print(f"  [AVISO] Falha ao remover destino {item}: {Error}")
                    continue

            try:
                shutil.move(origem, destino)
            except Exception as Error:
                print(f"  [ERRO] Falha ao mover {item}: {Error}")

        try:
            shutil.rmtree(index_dist, onerror=handle_remove_readonly)
        except Exception as Error:
            print(f"  [AVISO] Falha ao remover pasta index.dist: {Error}")

    # 2. Reorganizar FileORZ.dist (Organizador) -> Mover para FileORZ/dist/
    dist_final = os.path.join(output_path, "dist")
    fileorz_dist_orig = os.path.join(dist_final, "FileORZ.dist")
    if os.path.exists(fileorz_dist_orig):
        print(f"  Movendo arquivos de FileORZ.dist/ para {OUTPUT_DIR}/dist/")
        for item in os.listdir(fileorz_dist_orig):
            origem = os.path.join(fileorz_dist_orig, item)
            destino = os.path.join(dist_final, item)

            if os.path.exists(destino):
                try:
                    if os.path.isdir(destino):
                        shutil.rmtree(destino, onerror=handle_remove_readonly)
                    else:
                        os.remove(destino)
                except Exception as Error:
                    print(f"  [AVISO] Falha ao remover destino {item}: {Error}")
                    continue

            try:
                shutil.move(origem, destino)
            except Exception as Error:
                print(f"  [ERRO] Falha ao mover {item}: {Error}")

        try:
            shutil.rmtree(fileorz_dist_orig, onerror=handle_remove_readonly)
        except Exception as Error:
            print(f"  [AVISO] Falha ao remover pasta FileORZ.dist: {Error}")


def copiar_python3_dll():
    """Copia o python3.dll (stable ABI) para a build.

    O psutil é compilado com Py_LIMITED_API no Windows e o _psutil_windows.pyd
    depende de python3.dll, não de python312.dll. O Nuitka não rastreia essa
    dependência, então sem esse DLL o app morre no 'import psutil' com
    ImportError no LoadLibraryExW.
    """
    print("\nCopiando python3.dll (stable ABI, exigido pelo psutil)...")

    origens = [
        os.path.join(sys.base_prefix, "python3.dll"),
        os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "python3.dll"),
    ]
    origem = next((caminho for caminho in origens if os.path.isfile(caminho)), None)

    if origem is None:
        print("  [ERRO] python3.dll não encontrado no Python usado no build")
        raise RuntimeError(
            "python3.dll não encontrado: a build geraria um app com falha no 'import psutil'"
        )

    destinos = [
        os.path.join(BASE_DIR, OUTPUT_DIR, "python3.dll"),
        os.path.join(BASE_DIR, OUTPUT_DIR, "dist", "python3.dll"),
    ]

    for destino in destinos:
        try:
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            shutil.copy2(origem, destino)
            print(f"  [OK] python3.dll copiado para: {destino}")
        except Exception as Error:
            print(f"  [ERRO] Falha ao copiar python3.dll para {destino}: {Error}")
            raise RuntimeError("Falha ao copiar python3.dll para a build")


def criar_keywords_padrao():
    print("\nCriando Key_Words.json padrão...")
    keywords = {
        "Nota Fiscal": [
            "Nota Fiscal",
            "NÚMERO DA NOTA",
            "NUMERO DA NOTA",
            "SIMPLES NACIONAL",
            "NOTA FISCAL DE SERVIÇOS ELETRÔNICA",
            "NOTA FISCAL DE SERVIÇOS ELETRONICA,",
            "Nota Fiscal Eletrônica",
            "Nota Fiscal Eletronica",
            "NFS-e",
            "NFS",
            "DANFE",
            "Série",
            "Serie",
            "PIS",
            "COFINS",
        ],
        "Contratos": [
            "Contrato",
            "contrato",
            "Assinatura",
            "Cláusula",
            "Documento",
            "documento",
            "Fiador",
            "fiador",
            "TERMO DE ADESÃO",
            "ADESÃO",
        ],
        "Boleto": [
            "Data de validade",
            "Código de barras",
            "nome do beneficiário",
            "Boleto",
            "Vencimento",
            "quantidade de parcela",
            "parcela",
            "Número do document",
            "Valor documento",
            "Número document",
            "Pagador",
            "Beneficiário Final",
            "BENEFICIÁRIO",
            "Beneficiario",
        ],
    }

    # Salva na pasta do projeto e na pasta da build/dist
    dist_proj_kw = os.path.join(BASE_DIR, "dist", "Key_Words.json")
    build_kw = os.path.join(BASE_DIR, OUTPUT_DIR, "dist", "Key_Words.json")

    for path in [dist_proj_kw, build_kw]:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(keywords, f, indent=4, ensure_ascii=False)
            print(f"  [OK] Key_Words.json criado em: {path}")
        except Exception as Error:
            print(f"  [ERRO] Falha ao criar Key_Words em {path}: {Error}")


def criar_config_padrao():
    print("\nCriando config.json padrão...")
    config = {
        "lang": "pt-br",
        "timeverification": "5",
        "Startup": False,
        "Folder": "",
        "AutoDelete": False,
        "Enviar Para Lixeira": True,
        "Excluir permanentemente": False,
        "AdvancedOrganize": False,
        "AutoDeleteConfig": {
            "Por Data de Criação": True,
            "Por Data de Modificação": False,
            "Dias para Auto Deletar": "15",
        },
        "folder_delete": {
            "ativado": False,
            "lixeira": True,
            "excluir_permanentemente": False,
            "pastas_ORZ": False,
            "todas": True,
        },
    }

    # Salva na pasta do projeto para referência (opcional, mantido conforme original)
    dist_proj_config = os.path.join(BASE_DIR, "dist", "config.json")
    os.makedirs(os.path.dirname(dist_proj_config), exist_ok=True)

    # Salva na pasta da build
    build_config_path = os.path.join(BASE_DIR, OUTPUT_DIR, "dist", "config.json")

    for path in [dist_proj_config, build_config_path]:
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            print(f"  [OK] config.json criado em: {path}")
        except Exception as Error:
            print(f"  [ERRO] Falha ao criar config em {path}: {Error}")


def criar_ext_padrao():
    print("\nCriando ext.json padrão...")
    config = {
        "development": {
            ".bin": True,
            ".htm": True,
            ".html": True,
            ".cfg": True,
            ".alg": True,
            ".md": True,
            ".ftl": True,
            ".json": True,
            ".py": True,
            ".bat": True,
            ".cmd": True,
            ".ps1": True,
            ".sh": True,
            ".ini": True,
            ".js": True,
            ".ts": True,
            ".css": True,
            ".java": True,
            ".cpp": True,
            ".cs": True,
            ".php": True,
            ".c": True,
            ".net": True,
            ".pyd": True,
            ".lexical": True,
            ".dll": True,
        },
        "documents": {
            ".pdf": True,
            ".doc": True,
            ".txt": True,
            ".pptx": True,
            ".docx": True,
            ".xlsx": True,
            ".xlsm": True,
            ".csv": True,
            ".xls": True,
            ".dotm": True,
            ".ponto": True,
            ".dotx": True,
            ".htm": True,
            ".html": True,
            ".cfg": True,
            ".alg": True,
            ".ftl": True,
            ".ppt": True,
            ".md": True,
        },
        "videos": {
            ".mov": True,
            ".mp4": True,
            ".avi": True,
            ".av1": True,
            ".mpeg-2": True,
            ".avchd": True,
            ".aac": True,
            ".mkv": True,
            ".divx": True,
            ".h.264": True,
            ".mpeg-1": True,
            ".wmv": True,
        },
        "audios": {
            ".mp3": True,
            ".wav": True,
            ".flac": True,
            ".3GP": True,
            ".M4A": True,
            ".ogg": True,
            ".wma": True,
            ".m4a": True,
            ".webm": True,
        },
        "compressed": {
            ".rar": True,
            ".zip": True,
            ".zpix": True,
            ".7z": True,
            ".rar5": True,
            ".iso": True,
            ".gzip": True,
            ".7-zip": True,
            ".tar": True,
        },
        "fonts": {".ttf": True, ".eot": True, ".woff": True, ".woff2": True},
        "setups": {
            ".exe": True,
            ".msi": True,
            ".appx": True,
            ".appxbundle": True,
            ".msix": True,
            ".apk": True,
            ".Msixbundle": True,
        },
        "images": {
            ".jpg": True,
            ".jpeg": True,
            ".png": True,
            ".bmp": True,
            ".tiff": True,
            ".gif": True,
            ".cr3": True,
            ".cr2": True,
            ".exif": True,
            ".psd": True,
            ".af": True,
            ".eps": True,
            ".ai": True,
            ".svg": True,
            ".webp": True,
            ".heic": True,
            ".heif": True,
            ".raw": True,
            ".img": True,
        },
    }

    # Salva na pasta do projeto para referência (opcional, mantido conforme original)
    dist_proj_config = os.path.join(BASE_DIR, "dist", "category.json")
    os.makedirs(os.path.dirname(dist_proj_config), exist_ok=True)

    # Salva na pasta da build
    build_config_path = os.path.join(BASE_DIR, OUTPUT_DIR, "dist", "category.json")

    for path in [dist_proj_config, build_config_path]:
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            print(f"  [OK] config.json criado em: {path}")
        except Exception as Error:
            print(f"  [ERRO] Falha ao criar config em {path}: {Error}")


def alterar_config_build():
    print("\nAjustando configurações da build...")
    try:
        # Carrega e salva usando as funções de utils para garantir consistência
        config_path = os.path.join(BASE_DIR, OUTPUT_DIR, "dist", "config.json")
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)

            config["timeverification"] = "5"
            config["Startup"] = False
            config["Folder"] = "pasta de organização"

            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            print("  [OK] Configurações da build ajustadas")
        else:
            print("  [AVISO] config.json não encontrado na build para ajuste")
    except Exception as Error:
        print(f"  [ERRO] Erro ao ajustar config: {Error}")


def limpar_temporarios():
    print("\nLimpando arquivos temporários...")
    pastas_temp = [
        os.path.join(BASE_DIR, "index.build"),
        os.path.join(BASE_DIR, "index.dist"),
        os.path.join(BASE_DIR, "index.onefile-build"),
        os.path.join(BASE_DIR, "FileORZ.build"),
        os.path.join(BASE_DIR, "FileORZ.dist"),
        os.path.join(BASE_DIR, "FileORZ.onefile-build"),
        os.path.join(BASE_DIR, OUTPUT_DIR, "index.build"),
        os.path.join(BASE_DIR, OUTPUT_DIR, "index.dist"),
        os.path.join(BASE_DIR, OUTPUT_DIR, "dist", "FileORZ.build"),
        os.path.join(BASE_DIR, OUTPUT_DIR, "dist", "FileORZ.dist"),
    ]

    for caminho in pastas_temp:
        if os.path.exists(caminho):
            try:
                if os.path.isdir(caminho):
                    shutil.rmtree(caminho, onerror=handle_remove_readonly)
                else:
                    os.remove(caminho)
                print(f"  [OK] {caminho} removido")
            except Exception as Error:
                print(f"  [ERRO] Erro ao limpar {caminho}: {Error}")
        else:
            print(f"  [OK] {caminho} já não existe")


def locales_build():
    locate_origem = os.path.join(BASE_DIR, "locate")
    path_dist = os.path.join(BASE_DIR, OUTPUT_DIR, "locate")
    os.makedirs(path_dist, exist_ok=True)
    print("\nCopiando locales para a build...")
    if os.path.exists(locate_origem):
        for item in os.listdir(locate_origem):
            origem_item = os.path.join(locate_origem, item)
            destino_item = os.path.join(path_dist, item)
            try:
                if os.path.isfile(origem_item):
                    shutil.copy2(origem_item, destino_item)
                    print(f"  [OK] {item} copiado para a build")
                elif os.path.isdir(origem_item):
                    shutil.copytree(origem_item, destino_item, dirs_exist_ok=True)
                    print(f"  [OK] Pasta {item} copiada para a build")
            except Exception as Error:
                print(f"  [ERRO] Falha ao copiar {item}: {Error}")
    else:
        print(f"  [ERRO] Pasta locate não encontrada em: {locate_origem}")


def assinar_binarios():
    print("\nAssinando binários...")
    exe_path = os.path.join(BASE_DIR, OUTPUT_DIR, "dist", "FileORZ.exe")
    if os.path.exists(exe_path):
        try:
            generate_keys()
            sign_file(exe_path, "private_key.pem")
            # verify_file precisa de 3 argumentos conforme definição
            verify_file(exe_path, exe_path + ".sig", "public_key.pem")
            print("  [OK] Binário assinado com sucesso")
        except Exception as Error:
            print(f"  [ERRO] Erro ao assinar binário: {Error}")
    else:
        print("  [AVISO] Executável não encontrado para assinatura")


def setup_compiler():
    try:
        iscc_path = r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
        if not os.path.exists(iscc_path):
            iscc_path = r"C:\Program Files\Inno Setup 6\ISCC.exe"
        comando = [
            iscc_path,
            os.path.join(BASE_DIR, "setup_temp.iss"),
        ]
        subprocess.run(comando, check=True)
        print("  [OK] Setup criado com sucesso")
    except subprocess.CalledProcessError as Error:
        print(f"Erro ao Criar o Setup: {Error}")
        raise


def git_comands(v):
    from pathlib import Path

    try:
        tag = f"v{v}"
        installer_path = Path(BASE_DIR) / "inno" / f"FileORZ_install_{v}.exe"

        print(f"\nCriando tag e release para a versão {tag}...")

        # 1. Cria ou atualiza a tag anotada localmente
        subprocess.run(["git", "tag", "-f", "-a", tag, "-m", f"versão {v}"], check=True)
        print(f"  [OK] Tag {tag} criada localmente")

        # 2. Faz o push da tag para o remoto (origin)
        try:
            subprocess.run(["git", "push", "origin", tag, "--force"], check=True)
            print(f"  [OK] Tag {tag} enviada com sucesso (origin)")
        except subprocess.CalledProcessError as e:
            print(
                f"  [AVISO] Falha ao enviar tag para origin ({e}), prosseguindo com GitHub CLI..."
            )

        # 3. Cria a release ou faz upload do instalador no GitHub
        if not installer_path.exists():
            print(f"  [ERRO] Instalador não encontrado no caminho: {installer_path}")
            return

        github_repo = "ThainanViniciusKatchan/FileORZ"
        try_count = 0
        while try_count < 3:
            try:
                subprocess.run(
                    [
                        "gh",
                        "release",
                        "create",
                        tag,
                        str(installer_path),
                        "--repo",
                        github_repo,
                        "--title",
                        f"Versão {v}",
                        "--notes",
                        f"Lançamento da versão {v}",
                    ],
                    check=True,
                )
                print("  [OK] Release e instalador criados no GitHub com sucesso!")
                break
            except subprocess.CalledProcessError:
                try:
                    subprocess.run(
                        [
                            "gh",
                            "release",
                            "upload",
                            tag,
                            str(installer_path),
                            "--repo",
                            github_repo,
                            "--clobber",
                        ],
                        check=True,
                    )
                    print(
                        "  [OK] Instalador atualizado na release existente no GitHub!"
                    )
                    break
                except subprocess.CalledProcessError as e:
                    print(f"  [AVISO] Tentativa {try_count + 1} de upload falhou: {e}")
                    try_count += 1
                    sleep(2)

    except subprocess.CalledProcessError as Error:
        print(f"Erro ao Criar a tag ou release: {Error}")


def gravar_nova_versao(type_version):
    from utils import version

    vertion = version.__version__

    parts = vertion.split(".")
    major = int(parts[0])
    minor = int(parts[1])
    patch = int(parts[2])

    if type_version == 1:
        major += 1
        minor = 0
        patch = 0
    elif type_version == 2:
        minor += 1
        patch = 0
    elif type_version == 3:
        patch += 1

    new_version = f"{major}.{minor}.{patch}"
    print(f"Versão Nova: {new_version}")

    with open(
        os.path.join(os.getcwd(), "utils", "version.py"), "w", encoding="utf-8"
    ) as file:
        file.write(f'__version__ = "{new_version}"\n')

    return new_version


def criar_iss_temp(v):

    with open(os.path.join(os.getcwd(), "Setup.iss"), "r", encoding="utf-8") as file:
        content = file.read()
    content = content.replace("{{VERSION}}", v)

    with open(
        os.path.join(os.getcwd(), "setup_temp.iss"), "w", encoding="utf-8"
    ) as file:
        file.write(content)


if __name__ == "__main__":
    ETAPAS = [
        ("Matar processos existentes", matar_processos),
        ("Limpar builds anteriores", limpar_builds_anteriores),
        ("Criar pasta de build", criar_pasta_build),
        ("Compilar UI", compilar_ui),
        ("Compilar Organizador", compilar_organizador),
        ("Reorganizar estrutura", reorganizar_estrutura),
        ("Copiar python3.dll", copiar_python3_dll),
        ("Criar Key_Words padrão", criar_keywords_padrao),
        ("Criar config padrão", criar_config_padrao),
        ("Criar ext padrão", criar_ext_padrao),
        ("Ajustar configurações", alterar_config_build),
        ("Copiando as traduções e criando a pasta: Locale", locales_build),
        ("Limpar arquivos temporários", limpar_temporarios),
        ("Assinar binários", assinar_binarios),
        ("Criando arquivo setup_temp.iss", criar_iss_temp),
        ("Criando o Setup de Instação", setup_compiler),
        ("Criando a tag e release no GitHub", git_comands),
    ]

    type_version = int(
        input(
            "Qual o tipo de versão: \n"
            "[0] Teste \n"
            "[1] major \n"
            "[2] minor \n"
            "[3] Patch:\n"
        )
    )
    print("\n" + "=" * 50)
    print("INICIANDO BUILD: FileORZ")
    print("=" * 50)
    sleep(1)

    if type_version > 0:
        v = gravar_nova_versao(type_version)
        print("Nova versão gravada com sucesso!")
    else:
        from utils.version import __version__ as v

    for nome, func in ETAPAS:
        print(f"\n>>> ETAPA: {nome}")
        sleep(2)
        try:
            if nome in (
                "Criando arquivo setup_temp.iss",
                "Criando a tag e release no GitHub",
            ):
                func(v)
                print(f"--- {nome} concluído ---")
            else:
                func()
                sleep(1)
                print(f"--- {nome} concluído ---")
        except Exception as e:
            print(f"🛑 ERRO FATAL em {nome}: {e}")
            sys.exit(1)
        sleep(1)

    print("\n" + "=" * 50)
    print("✅ COMPILAÇÃO CONCLUÍDA COM SUCESSO!")
    print("=" * 50)
