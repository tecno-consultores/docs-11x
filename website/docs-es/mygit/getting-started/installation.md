# Instalación

## Requisitos

- `python3 >= 3.11` (no requiere paquetes externos en tiempo de ejecución)
- `git`
- `ssh` (para transporte Git sobre SSH)
- `gnupg` (opcional, para commits y etiquetas firmados con GPG mediante `sup` / `--sign`)

## Ubuntu 24.04 LTS y Ubuntu 26.04 LTS (PPA Launchpad DEB822 Nativo + `myapt`)

Los paquetes `.deb` oficiales (`Architecture: all`, `Multi-Arch: foreign`, dependencias de compilación `python3-wheel` + `python3-pytest <!nocheck>`, `preinst` acotado a `< 2.0.0-1` con guarda de symlinks y soporte `${DPKG_ROOT}`, autocompletados `bash`/`zsh`/`fish` y manpage verificada con `groff`) se publican en Launchpad en [ppa:sinfallas/stuff](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) mediante `.sources` DEB822 nativo con la huella OpenPGP v4 fijada `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2` (cero `software-properties-common`, cero `add-apt-repository`):

```bash
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2" \
  | sudo tee /etc/apt/keyrings/sinfallas-stuff.asc >/dev/null
printf 'Types: deb\nURIs: https://ppa.launchpadcontent.net/sinfallas/stuff/ubuntu\nSuites: %s\nComponents: main\nSigned-By: /etc/apt/keyrings/sinfallas-stuff.asc\n' \
  "$(. /etc/os-release && printf '%s' "${VERSION_CODENAME}")" \
  | sudo tee /etc/apt/sources.list.d/sinfallas-stuff.sources >/dev/null
sudo apt-get update && sudo apt-get install -y myapt
sudo myapt install mygit
```

Verifica la instalación:

```bash
mygit --version
```

## PyPI (`mygit-cli`) — Linux y macOS (Windows vía WSL2)

Publicado en PyPI como [mygit-cli](https://pypi.org/project/mygit-cli/) (instala el comando de consola `mygit`). `mygit` requiere un entorno POSIX (`fcntl`, `O_NOFOLLOW`, permisos estrictos `0600`) en Linux y macOS; en Windows, ejecútalo dentro de **WSL2**:

=== "uv (Recomendado)"

    ```bash
    uv tool install mygit-cli
    ```

=== "pipx"

    ```bash
    pipx install mygit-cli
    ```

=== "Efímero (`uvx`)"

    ```bash
    uvx --from mygit-cli mygit --help
    ```

=== "pip"

    ```bash
    pip install --user mygit-cli
    ```

## Código fuente local o etiqueta de release

```bash
# Instalar desde un checkout local
pip install --no-build-isolation .

# Ejecutar directamente mediante el lanzador del repositorio
./mygit --help

# Ejecutar como módulo de Python
PYTHONPATH=src python3 -m mygit --help

# Instalar una etiqueta fijada de GitHub con pipx
pipx install git+https://github.com/sinfallas/mygit.git
```

## Mantener `mygit` actualizado

`mygit` detecta cómo fue instalado (`uv-tool`, `pipx`, `pip`, `deb-apt` o `source`) y protege los paquetes del sistema frente a modificaciones accidentales:

```bash
# Comprobación de solo lectura contra PyPI
mygit upgrade --check

# Actualizar instalaciones gestionadas por PyPI (uv tool, pipx o pip)
mygit upgrade

# Actualización no interactiva (requiere confirmación explícita)
mygit upgrade --yes --json
```

!!! info "Paquetes Debian / Ubuntu PPA"
    Cuando `mygit` se instala mediante `.deb` / `apt`, `mygit upgrade` nunca modifica paquetes del sistema y muestra el comando exacto de actualización manual:
    ```bash
    sudo apt update && sudo apt upgrade mygit
    ```

### Aviso pasivo de actualización en terminal interactiva

Las ejecuciones humanas en TTY interactiva muestran como máximo una línea en `stderr` almacenada en caché (24 horas positiva / 1 hora de caché negativa ante errores de red en `$XDG_CACHE_HOME/mygit/update-check.json`, por defecto `~/.cache/mygit/update-check.json`, modo `0600`) cuando existe una versión más reciente en PyPI.

Las comprobaciones se **desactivan automáticamente** (cero llamadas HTTP y cero salida adicional) siempre que se cumpla alguna de las siguientes condiciones:

- Se pasa `--json`
- `stderr` / `stdin` no es una TTY
- La variable de entorno `CI` está definida
- `MYGIT_READ_ONLY=1` o `[safety].read_only = true` están activos (`mygit upgrade` además impone `MYGIT_READ_ONLY=1` con código de salida `6` antes de realizar ninguna petición a PyPI)
- `MYGIT_NO_UPDATE_CHECK=1` está definido
