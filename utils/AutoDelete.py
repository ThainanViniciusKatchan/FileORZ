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

from datetime import datetime
import os
import sys
from send2trash import send2trash

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.Delete_folder import get_all_category_names
from utils.model import load_config


def _parse_days(raw_days) -> int | None:
    try:
        days = int(str(raw_days).strip())
    except (TypeError, ValueError):
        return None
    if days < 0:
        return None
    return days


def _delete_file(
    file_path: str, file_name: str, use_trash: bool, delete_permanently: bool
) -> bool:
    try:
        if use_trash:
            send2trash(file_path)
            print(f"O arquivo {file_name} foi enviado para a lixeira")
            return True
        if delete_permanently:
            os.remove(file_path)
            print(f"O arquivo {file_name} foi excluído permanentemente")
            return True
    except Exception as error:
        print(f"[ERRO] Falha ao excluir '{file_path}': {error}")
    return False


def AutoDelete():
    config = load_config("dist", "config")
    if not config.get("AutoDelete", False):
        print("Configuração de auto-delete desativada")
        return

    use_trash = bool(config.get("Enviar Para Lixeira", False))
    delete_permanently = bool(config.get("Excluir permanentemente", False))
    if not use_trash and not delete_permanently:
        print("[AVISO] Nenhum modo de exclusão de arquivos está selecionado.")
        return

    cfg = config.get("AutoDeleteConfig", {})
    by_create_date = bool(cfg.get("Por Data de Criação", False))
    by_modify_date = bool(cfg.get("Por Data de Modificação", False))
    if not by_create_date and not by_modify_date:
        print("[AVISO] Nenhum filtro de data está selecionado para auto-delete.")
        return

    days_config = _parse_days(cfg.get("Dias para Auto Deletar", "15"))
    if days_config is None:
        print("[AVISO] Valor inválido em 'Dias para Auto Deletar'.")
        return

    base_folder = config.get("Folder", "")
    if not base_folder or not os.path.isdir(base_folder):
        print(f"A pasta principal '{base_folder}' não foi encontrada ou não existe")
        return

    category_names = get_all_category_names()
    now = datetime.now()
    found_category = False
    deleted_count = 0

    try:
        entries = os.listdir(base_folder)
    except OSError as error:
        print(f"[ERRO] Falha ao listar '{base_folder}': {error}")
        return

    for entry_name in entries:
        category_path = os.path.join(base_folder, entry_name)
        if (
            not os.path.isdir(category_path)
            or entry_name.lower() not in category_names
        ):
            continue

        found_category = True
        for root, _, files in os.walk(category_path):
            for file_name in files:
                file_path = os.path.join(root, file_name)
                try:
                    stat_info = os.stat(file_path)
                except OSError as error:
                    print(f"[ERRO] Falha ao ler '{file_path}': {error}")
                    continue

                should_delete = False
                if by_create_date:
                    create_date = datetime.fromtimestamp(
                        getattr(stat_info, "st_birthtime", stat_info.st_ctime)
                    )
                    if (now - create_date).days >= days_config:
                        should_delete = True

                if not should_delete and by_modify_date:
                    modify_date = datetime.fromtimestamp(stat_info.st_mtime)
                    if (now - modify_date).days >= days_config:
                        should_delete = True

                if should_delete and _delete_file(
                    file_path, file_name, use_trash, delete_permanently
                ):
                    deleted_count += 1

    if not found_category:
        print(f"Nenhuma pasta de categoria encontrada em '{base_folder}'.")
    elif deleted_count == 0:
        print(
            f"Nenhum arquivo atingiu {days_config} dias para exclusão."
        )


if __name__ == "__main__":
    AutoDelete()
