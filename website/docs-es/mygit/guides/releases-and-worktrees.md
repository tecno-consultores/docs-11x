# Releases SemVer y Worktrees paralelos

## Flujo de releases SemVer (`mygit rel` / `mygit release`)

`mygit` incluye un flujo de releases SemVer *local-first* que evita colisiones de versiones entre ramas locales, ramas remotas y etiquetas, genera notas de lanzamiento desde Conventional Commits y etiqueta limpiamente sin hacer push automático salvo que se solicite.

Tanto `mygit release` como su alias corto `mygit rel` están soportados.

### 1. Planificar la siguiente versión (solo lectura)

```bash
mygit rel plan feat        # incremento minor -> release/vX.Y.0
mygit rel plan fix         # incremento patch -> bugfix/vX.Y.Z
mygit rel plan hotfix      # incremento patch -> hotfix/vX.Y.Z
mygit rel plan major       # incremento major -> release/vX.0.0
mygit rel plan patch --step 2 --json
```

`plan` verifica que el árbol de trabajo esté limpio en una rama permitida de `[release].base_branches`, inspecciona referencias remotas en solo lectura mediante `git ls-remote --heads --tags` (`0` escrituras en `.git/`, usado también en `--dry-run` de `release start`/`tag`) junto a `refs/tags`, `refs/heads` y `refs/remotes` para saltar versiones ya reservadas (partiendo limpiamente de `v0.0.0` si no existen etiquetas) y advierte cuando la última etiqueta no es ancestro de `HEAD`.

### 2. Iniciar una rama de release (worktree aislado opcional)

```bash
# Crear la rama release/vX.Y.Z en el checkout actual
mygit rel start feat

# O crearla directamente en un worktree hermano aislado
mygit rel start feat --worktree --quiet-ok
```

`start` guarda los metadatos `branch.<name>.mygit-release-base` y `branch.<name>.mygit-release-type` en la configuración local de Git y respeta `MYGIT_READ_ONLY=1` (código de salida `6`).

### 3. Generar notas de Conventional Commits (solo lectura)

```bash
mygit rel notes
mygit rel notes --from <prev-tag> --to HEAD --max-bytes 4096 --json
```

Agrupa los Conventional Commits (excluyendo commits de *merge*) en `Breaking Changes`, `Features`, `Fixes`, `Security` (`security:`), `Documentation` (`docs:`), `Performance`, `Refactor` y `Chores` (incluyendo el mapeo de `build`, `ci`, `test`, `style` y `revert`) bajo un presupuesto estricto `--max-bytes`. Las referencias inexistentes o con prefijo `-` en `--from`/`--to` fallan cerradas con código de salida `2`. En modo `--json`, el Markdown duplicado se omite por defecto (pasa `--include-markdown` para incluirlo).

### 4. Crear la etiqueta de release (*local-first*)

```bash
# Etiqueta anotada local (nunca hace push automático)
mygit rel tag --no-edit

# Etiqueta firmada con GPG usando un archivo explícito de notas
mygit rel tag --sign --notes-file RELEASE_NOTES.md

# Etiquetar Y hacer push de la rama (-u) + etiqueta en un paso explícito
mygit rel tag --no-edit --push
```

!!! warning "Protección contra bloqueos de editor sin TTY y `O_NOFOLLOW`"
    En ejecuciones no interactivas / sin TTY, `mygit rel tag` exige `--no-edit` o `--notes-file PATH`; de lo contrario aborta de inmediato con código de salida `6` en lugar de colgarse en `GIT_EDITOR`. `--notes-file` impone lecturas `O_NOFOLLOW` de archivo regular (rechazando enlaces simbólicos), las etiquetas siempre se crean con `--cleanup=verbatim` y las etiquetas duplicadas se rechazan con código de salida `2`.

Personaliza `base_branches`, `remote` y `tag_prefix` bajo `[release]` en [Configuración (`config.toml`)](configuration.md). El valor `git_timeout_sec` se propaga de extremo a extremo en todos los flujos Git (`context`, `daily`, `remotes`, `release`, `release_notes` y `mirror`), y las vistas IA (`ai_views.py`) fijan `diff.noprefix=false`, `diff.mnemonicPrefix=false` y `--no-renames` para un parseo determinista.

---

## Worktrees paralelos (`mygit wt`)

Trabaja en múltiples ramas de funcionalidad o subagentes IA en paralelo dentro de worktrees hermanos aislados, sin usar `git stash` ni cambiar de rama en tu checkout principal.

```bash
# Crear rama (si falta), adjuntar worktree y copiar archivos relativos permitidos
mygit wt create feat/auth --base main --copy-file env.example

# Listar todos los worktrees con rama, HEAD corto, estado dirty, ahead/behind y conteos
mygit wt list --json

# Podar worktrees secundarios huérfanos o fusionados (omite los dirty como DIRTY_SKIPPED)
mygit wt clean --merged --dry-run
mygit wt clean --merged
```

### Barreras de seguridad al copiar archivos en worktrees
- Los archivos relativos configurados en `[worktree].copy_files` o pasados con `--copy-file` se abren estrictamente con **`O_NOFOLLOW`** + verificación de archivo regular, rechazando cualquier enlace simbólico así como *path traversal* (`..`, rutas absolutas -> código de salida `2`).
- Los archivos que coincidan con `[safety].secret_path_globs` (como `.env`, `*.pem`, `*.key`) o contengan firmas de credenciales incrustadas (incluidos **tokens `npm_`**, GitHub/GitLab/AWS y claves PEM) se bloquean con código de salida `6` salvo que se pase explícitamente `--allow-risky`.
- Los worktrees *bare* se gestionan de forma limpia junto a los worktrees enlazados, y los alias heredados `wt-list`, `wt-add` y `wt-rm` siguen soportados por compatibilidad.
