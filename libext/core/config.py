import os
import json
from typing import Dict, Optional, Any

class ConfigManager:
    def __init__(self, config_name: str, default_config=None):
        self._config_name = config_name
        self._filepath = f"./config/{config_name}.json"
        self.default_config = default_config if default_config is not None else {}
        self.config: Dict = {}
        self.load()

    @property
    def filepath(self) -> str:
        return self._filepath

    @property
    def name(self) -> str:
        return self._config_name

    def _ensure_dir(self) -> None:
        directory = self._filepath.rsplit('/', 1)[0]
        try:
            os.stat(directory)
        except OSError:
            os.mkdir(directory)

    def load(self, from_memory: Optional[Dict] = None):
        if from_memory is not None:
            if isinstance(from_memory, str):
                try:
                    self.config = json.loads(from_memory)
                except ValueError:
                    pass
            elif isinstance(from_memory, dict):
                self.config = from_memory.copy()
            return self.config
        try:
            with open(self._filepath, 'r') as f:
                self.config = json.load(f)
        except (OSError, ValueError):
            self.config = self.default_config.copy()
            self.save()
        return self.config

    def save(self, new_config: Optional[Dict] = None) -> bool:
        if new_config is not None:
            self.config = new_config
        tmp_path = self._filepath + ".tmp"
        try:
            self._ensure_dir()
            with open(tmp_path, 'w') as f:
                json.dump(self.config, f)
            try:
                os.remove(self._filepath)
            except OSError:
                pass
            os.rename(tmp_path, self._filepath)
            return True
        except OSError as e:
            print(f"Ошибка записи на flash: {e}")
            return False
