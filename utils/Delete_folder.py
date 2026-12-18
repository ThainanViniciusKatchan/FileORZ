"""
Copyright (C) 2026 Thainan Vinicius Katchan

This file is part of FileORZ.

FileORZ is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

FileORZ is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with FileORZ.  If not, see <https://www.gnu.org/licenses/
"""

from os import path, listdir, rmdir, walk
import sys
from send2trash import send2trash

sys.path.insert(0, path.dirname(path.dirname(path.abspath(__file__))))
from utils import folder, exts


def get_all_category_names():
    names = {"outros", "other"}
    try:
        names.update(cat.lower() for cat in exts.Extensions().all_category)
    except Exception as Error:
        print(f"[AVISO] Erro ao carregar categorias: {Error}")
    try:
        from utils.model import script_dir, load_config

        locate_dir = path.join(script_dir(), "locate")
        if path.exists(locate_dir):
            for file in listdir(locate_dir):
                if file.endswith(".json"):
                    lang_code = path.splitext(file)[0]
                    try:
                        data = load_config("locate", lang_code)
                        cats = data.get("category", {})
                        for val in cats.values():
                            if isinstance(val, str):
                                names.add(val.lower())
                    except Exception as Error:
                        print(f"[AVISO] Erro ao carregar tradução '{lang_code}': {Error}")
    except Exception as Error:
        print(f"[AVISO] Erro ao listar diretório de traduções: {Error}")
    return names


def _delete_empty_folder(folder_path: str, use_trash: bool, delete_permanently: bool):
    try:
        if path.exists(folder_path) and path.isdir(folder_path) and not listdir(folder_path):
            if use_trash:
                send2trash(folder_path)
                print(f"[AutoDelete Pasta] Enviada para lixeira: {folder_path}")
            elif delete_permanently:
                rmdir(folder_path)
                print(f"[AutoDelete Pasta] Excluída permanentemente: {folder_path}")
    except Exception as Error:
        print(f"[ERRO] Falha ao remover pasta '{folder_path}': {Error}")


def _prepare_folder_delete():
    current_main_folder = folder.Folder().Getfolder
    del_folder = folder.Delete_Folde()
    if not current_main_folder or not path.exists(current_main_folder):
        print(f"\nPasta principal {current_main_folder} não encontrada!")
        return None

    if not del_folder.Getativado:
        print("[INFO] Auto exclusão de pastas desabilitada.")
        return None

    use_trash = bool(del_folder.Getlixeira)
    delete_permanently = bool(del_folder.Getexcluir_permanentemente)
    if not use_trash and not delete_permanently:
        print("[AVISO] Nenhum modo de exclusão de pastas está selecionado.")
        return None

    return current_main_folder, use_trash, delete_permanently


def ORZ_folders():
    prepared = _prepare_folder_delete()
    if prepared is None:
        return
    current_main_folder, use_trash, delete_permanently = prepared

    all_cat_names = get_all_category_names()
    try:
        entries = listdir(current_main_folder)
    except Exception as Error:
        print(f"[ERRO] Falha ao listar '{current_main_folder}': {Error}")
        return

    for entry_name in entries:
        category_path = path.join(current_main_folder, entry_name)
        if not path.isdir(category_path) or entry_name.lower() not in all_cat_names:
            continue
        for root, dirs, _ in walk(category_path, topdown=False):
            for dir_name in dirs:
                _delete_empty_folder(
                    path.join(root, dir_name), use_trash, delete_permanently
                )
        _delete_empty_folder(category_path, use_trash, delete_permanently)


def all_folders():
    prepared = _prepare_folder_delete()
    if prepared is None:
        return
    current_main_folder, use_trash, delete_permanently = prepared

    for root, dirs, _ in walk(current_main_folder, topdown=False):
        for dir_name in dirs:
            _delete_empty_folder(
                path.join(root, dir_name), use_trash, delete_permanently
            )


if __name__ == "__main__":
    all_folders()
