import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.model import load_config, save_config


class AutoDelete:
    _VALID_MODES = ("Enviar Para Lixeira", "Excluir permanentemente")

    def __init__(
        self, AutoDell: bool = False, Trash: bool = False, Permanently: bool = False
    ):
        self._AutoDell = AutoDell
        self._Trash = Trash
        self._Permanently = Permanently

    @property
    def AutoDelete(self) -> bool:
        CONFIG = load_config("dist", "config")
        return CONFIG.get("AutoDelete", False)

    @property
    def GetAutoDelete(self) -> bool:
        return self.AutoDelete

    @AutoDelete.setter
    def AutoDelete(self, AutoDell: bool):
        CONFIG = load_config("dist", "config")
        CONFIG["AutoDelete"] = AutoDell
        save_config("dist", "config", CONFIG)
        self._AutoDell = AutoDell

    @property
    def Lixeira(self) -> bool:
        CONFIG = load_config("dist", "config")
        return CONFIG.get("Enviar Para Lixeira", False)

    @property
    def GetLixeira(self) -> bool:
        return self.Lixeira

    @Lixeira.setter
    def Lixeira(self, Trash: bool):
        CONFIG = load_config("dist", "config")
        CONFIG["Enviar Para Lixeira"] = Trash
        save_config("dist", "config", CONFIG)
        self._Trash = Trash

    @property
    def Permanente(self) -> bool:
        CONFIG = load_config("dist", "config")
        return CONFIG.get("Excluir permanentemente", False)

    @property
    def GetPermanente(self) -> bool:
        return self.Permanente

    @Permanente.setter
    def Permanente(self, Permanently: bool):
        CONFIG = load_config("dist", "config")
        CONFIG["Excluir permanentemente"] = Permanently
        save_config("dist", "config", CONFIG)
        self._Permanently = Permanently

    def GetFilters(self):
        CONFIG = load_config("dist", "config")
        return {key: CONFIG.get(key, False) for key in AutoDelete._VALID_MODES}

    def SetFilters(self, filter: str, value: bool):
        if filter not in AutoDelete._VALID_MODES:
            raise ValueError(f"Filtro inválido: {filter}")
        CONFIG = load_config("dist", "config")
        value = bool(value)
        if value:
            for key in AutoDelete._VALID_MODES:
                CONFIG[key] = key == filter
        else:
            CONFIG[filter] = False
        save_config("dist", "config", CONFIG)


class AutoDeleFilter:
    _VALID_FILTERS = ("Por Data de Criação", "Por Data de Modificação")

    def __init__(self, datacriacao: bool = False, datamodificacao: bool = False):
        self._DataCriacao = datacriacao
        self._DataModificacao = datamodificacao

    @property
    def DataCriacao(self) -> bool:
        CONFIG = load_config("dist", "config")
        return CONFIG.get("AutoDeleteConfig", {}).get("Por Data de Criação", False)

    @property
    def GetDataCriacao(self) -> bool:
        return self.DataCriacao

    @DataCriacao.setter
    def DataCriacao(self, datacriacao: bool):
        CONFIG = load_config("dist", "config")
        CONFIG.setdefault("AutoDeleteConfig", {})["Por Data de Criação"] = datacriacao
        save_config("dist", "config", CONFIG)
        self._DataCriacao = datacriacao

    @property
    def DataModificacao(self) -> bool:
        CONFIG = load_config("dist", "config")
        return CONFIG.get("AutoDeleteConfig", {}).get("Por Data de Modificação", False)

    @property
    def GetDataModificacao(self) -> bool:
        return self.DataModificacao

    @DataModificacao.setter
    def DataModificacao(self, datamodificacao: bool):
        CONFIG = load_config("dist", "config")
        CONFIG.setdefault("AutoDeleteConfig", {})["Por Data de Modificação"] = (
            datamodificacao
        )
        save_config("dist", "config", CONFIG)
        self._DataModificacao = datamodificacao

    def GetFilters(self):
        CONFIG = load_config("dist", "config")
        cfg = CONFIG.get("AutoDeleteConfig", {})
        return {key: cfg.get(key, False) for key in AutoDeleFilter._VALID_FILTERS}

    def SetFilters(self, filter: str, value: bool):
        if filter not in AutoDeleFilter._VALID_FILTERS:
            raise ValueError(f"Filtro inválido: {filter}")
        CONFIG = load_config("dist", "config")
        cfg = CONFIG.setdefault("AutoDeleteConfig", {})
        value = bool(value)
        if value:
            for key in AutoDeleFilter._VALID_FILTERS:
                cfg[key] = key == filter
        else:
            cfg[filter] = False
        save_config("dist", "config", CONFIG)


class Folder_Delete:
    _VALID_KEYS = (
        "lixeira",
        "excluir_permanentemente",
        "pastas_ORZ",
        "todas",
        "tudo",
        "ativado",
    )

    def __init__(self):
        pass

    @staticmethod
    def _ensure_section(config: dict) -> dict:
        if "folder_delete" not in config or not isinstance(
            config["folder_delete"], dict
        ):
            config["folder_delete"] = {
                "ativado": False,
                "lixeira": True,
                "excluir_permanentemente": False,
                "pastas_ORZ": False,
                "todas": True,
            }
        return config["folder_delete"]

    @property
    def Ativado(self):
        CONFIG = load_config("dist", "config")
        return CONFIG.get("folder_delete", {}).get("ativado", False)

    @property
    def GetAtivado(self):
        return self.Ativado

    @Ativado.setter
    def Ativado(self, ativado: bool):
        CONFIG = load_config("dist", "config")
        self._ensure_section(CONFIG)["ativado"] = ativado
        save_config("dist", "config", CONFIG)

    @property
    def Lixeira(self):
        CONFIG = load_config("dist", "config")
        return CONFIG.get("folder_delete", {}).get("lixeira", False)

    @property
    def GetLixeira(self):
        return self.Lixeira

    @Lixeira.setter
    def Lixeira(self, lixeira: bool):
        CONFIG = load_config("dist", "config")
        self._ensure_section(CONFIG)["lixeira"] = lixeira
        save_config("dist", "config", CONFIG)

    @property
    def Permanente(self):
        CONFIG = load_config("dist", "config")
        return CONFIG.get("folder_delete", {}).get("excluir_permanentemente", False)

    @property
    def GetPermanente(self):
        return self.Permanente

    @Permanente.setter
    def Permanente(self, perma: bool):
        CONFIG = load_config("dist", "config")
        self._ensure_section(CONFIG)["excluir_permanentemente"] = perma
        save_config("dist", "config", CONFIG)

    @property
    def PastaORZ(self):
        CONFIG = load_config("dist", "config")
        return CONFIG.get("folder_delete", {}).get("pastas_ORZ", False)

    @property
    def GetPastaORZ(self):
        return self.PastaORZ

    @PastaORZ.setter
    def PastaORZ(self, pastaORZ: bool):
        CONFIG = load_config("dist", "config")
        self._ensure_section(CONFIG)["pastas_ORZ"] = pastaORZ
        save_config("dist", "config", CONFIG)

    @property
    def Tudo(self):
        CONFIG = load_config("dist", "config")
        fd = CONFIG.get("folder_delete", {})
        return fd.get("todas", fd.get("tudo", False))

    @property
    def GetTudo(self):
        return self.Tudo

    @Tudo.setter
    def Tudo(self, tudo: bool):
        CONFIG = load_config("dist", "config")
        fd = self._ensure_section(CONFIG)
        fd["todas"] = tudo
        fd.pop("tudo", None)
        save_config("dist", "config", CONFIG)

    def GetFilters(self):
        CONFIG = load_config("dist", "config")
        fd = CONFIG.get("folder_delete", {})
        return {
            "lixeira": fd.get("lixeira", False),
            "excluir_permanentemente": fd.get("excluir_permanentemente", False),
            "pastas_ORZ": fd.get("pastas_ORZ", False),
            "todas": fd.get("todas", fd.get("tudo", False)),
        }

    def SetFilters(self, filter_key: str, value: bool):
        if filter_key not in self._VALID_KEYS:
            return
        CONFIG = load_config("dist", "config")
        fd = self._ensure_section(CONFIG)
        value = bool(value)
        if filter_key in ("lixeira", "excluir_permanentemente"):
            if value:
                fd["lixeira"] = filter_key == "lixeira"
                fd["excluir_permanentemente"] = filter_key == "excluir_permanentemente"
            else:
                fd[filter_key] = False
        elif filter_key in ("pastas_ORZ", "todas", "tudo"):
            target_key = "pastas_ORZ" if filter_key == "pastas_ORZ" else "todas"
            other_key = "todas" if target_key == "pastas_ORZ" else "pastas_ORZ"
            if value:
                fd[target_key] = True
                fd[other_key] = False
            else:
                fd[target_key] = False
            fd.pop("tudo", None)
        elif filter_key == "ativado":
            fd["ativado"] = value

        save_config("dist", "config", CONFIG)
