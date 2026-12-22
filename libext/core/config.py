import os
import json
from micropython import const

from micropython import const

class NodeTypes: # поправил опечатку Nonde -> Node
    UNKNOWN = const(0)
    VIRTUAL = const(1)
    OUR = const(2)


    USER = const(4)
    TESTER = const(4)
    DEVELOPER  = const(4)
    KANAKANA = const(6) # Может делать всё что угодно, но не может трогать главный репозиторий+Почти каждую команду можно отменить, принудительный бекап, выполняет самый трудные слияния
    RENDEV = const(7) # Может делать вот вообще что захочет
    NO_RETURN_MEMBER = const(7)  # поправил опечатку RETURNR -> RETURN



    # Кортеж имен: индекс строго равен значению константы
    _NAMES = (
        "UNKNOWN", "VIRTUAL", "OUR", "TRUSTED_TESTER", "TESTER",
        "UNTRUSTED_TESTER", "UNKNOWN_USER", "TRUSTED_USER", "DANGEROUS_USER",
        "RESERVED_DEVICE", "LEVEL1_ADMIN", "LEVEL2_ADMIN", "UNKNOWN_DEVELOPER",
        "DEVELOPER", "SENIOR_DEVELOPER", "LEAD_DEVELOPER", "VIRTUAL_HOST",
        "MAIN_HOST", "RENDEV", "NO_RETURN_MEMBER"
    )

    @classmethod
    def to_str(cls, val):
        if 0 <= val < len(cls._NAMES):
            return cls._NAMES[val]
        return "UNKNOWN"

    @classmethod
    def from_str(cls, name):
        try:
            return cls._NAMES.index(name)
        except ValueError:
            return cls.UNKNOWN


class ConfigNode:
    """Attribute-based access to nested JSON dictionaries."""
    __slots__ = ("_data",)
    def __init__(self, data: dict):
        object.__setattr__(self, "_data", data)
    def __getattr__(self, name):
        try:
            return _wrap(self._data[name])
        except KeyError:
            raise AttributeError(f"Configuration field '{name}' does not exist")
    def __setattr__(self, name, value):
        if name == "_data":
            object.__setattr__(self, name, value)
        else:
            self._data[name] = _unwrap(value)
    def __delattr__(self, name):
        try:
            del self._data[name]
        except KeyError:
            raise AttributeError(name)
    def __getitem__(self, key):
        return _wrap(self._data[key])
    def __setitem__(self, key, value):
        self._data[key] = _unwrap(value)
    def __contains__(self, key):
        return key in self._data
    def __repr__(self):
        return repr(self._data)
    def keys(self):
        return self._data.keys()
    def values(self):
        return self._data.values()
    def items(self):
        return self._data.items()
    def get(self, key, default=None):
        return _wrap(self._data.get(key, default))
    def update(self, other):
        self._data.update(_unwrap(other))

class ConfigList:
    """Attribute-compatible wrapper for JSON arrays."""
    __slots__ = ("_data",)
    def __init__(self, data: list):
        object.__setattr__(self, "_data", data)
    def __getitem__(self, index):
        return _wrap(self._data[index])
    def __setitem__(self, index, value):
        self._data[index] = _unwrap(value)
    def __delitem__(self, index):
        del self._data[index]
    def __len__(self):
        return len(self._data)
    def __iter__(self):
        for item in self._data:
            yield _wrap(item)
    def __repr__(self):
        return repr(self._data)
    def append(self, value):
        self._data.append(_unwrap(value))
    def extend(self, values):
        self._data.extend(_unwrap(v) for v in values)
    def insert(self, index, value):
        self._data.insert(index, _unwrap(value))
    def pop(self, index=-1):
        return _wrap(self._data.pop(index))
    def clear(self):
        del self._data[:]

def _wrap(value):
    if isinstance(value, dict):
        return ConfigNode(value)
    if isinstance(value, list):
        return ConfigList(value)
    return value

def _unwrap(value):
    if isinstance(value, ConfigNode):
        return value._data
    if isinstance(value, ConfigList):
        return value._data
    return value

class ConfigManager:
    def __init__(self, config_name: str, default_config=None):
        object.__setattr__(self, "_config_name", config_name)
        object.__setattr__(self, "_filepath", "./config/{}.json".format(config_name))
        object.__setattr__(self, "default_config", default_config if default_config is not None else {})
        object.__setattr__(self, "config", {})
        self.load()

    @property
    def filepath(self):
        return self._filepath

    @property
    def name(self):
        return self._config_name

    def __getattr__(self, name):
        try:
            return _wrap(self.config[name])
        except KeyError:
            raise AttributeError("Configuration field '{}' does not exist".format(name))

    def __setattr__(self, name, value):
        if name in ("_config_name", "_filepath", "default_config", "config"):
            object.__setattr__(self, name, value)
            return
        if hasattr(type(self), name):
            object.__setattr__(self, name, value)
            return
        self.config[name] = _unwrap(value)

    def __delattr__(self, name):
        try:
            del self.config[name]
        except KeyError:
            raise AttributeError(name)

    def __getitem__(self, key):
        return _wrap(self.config[key])

    def __setitem__(self, key, value):
        self.config[key] = _unwrap(value)

    def __contains__(self, key):
        return key in self.config

    def _ensure_dir(self):
        directory = self._filepath.rsplit("/", 1)[0]
        try:
            os.stat(directory)
        except OSError:
            os.mkdir(directory)

    def load(self, from_memory=None):
        if from_memory is not None:
            if isinstance(from_memory, str):
                try:
                    loaded = json.loads(from_memory)
                    if isinstance(loaded, dict):
                        self.config = loaded
                except ValueError:
                    pass
            elif isinstance(from_memory, dict):
                self.config = from_memory.copy()
            return self.config
        try:
            with open(self._filepath, "r") as f:
                loaded = json.load(f)
            if not isinstance(loaded, dict):
                raise ValueError("Configuration root must be a JSON object")
            self.config = loaded
        except (OSError, ValueError):
            # Clone default configuration to avoid sharing nested objects.
            self.config = json.loads(json.dumps(self.default_config))
            self.save()
        return self.config

    def save(self, new_config=None):
        if new_config is not None:
            self.config = _unwrap(new_config)
        tmp_path = self._filepath + ".tmp"
        try:
            self._ensure_dir()
            with open(tmp_path, "w") as f:
                json.dump(self.config, f)
            try:
                os.remove(self._filepath)
            except OSError:
                pass
            os.rename(tmp_path, self._filepath)
            return True
        except OSError as e:
            print("Ошибка записи на flash: {}".format(e))
            try:
                os.remove(tmp_path)
            except OSError:
                pass
            return False

    def reload(self):
        return self.load()

    def get(self, key, default=None):
        return _wrap(self.config.get(key, default))

    def update(self, values):
        self.config.update(_unwrap(values))

    def __repr__(self):
        return repr(self.config)

