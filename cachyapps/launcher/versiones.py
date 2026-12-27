"""Órdenes de git para saber si hay novedades y descargarlas (sin interfaz)."""
import os, subprocess


def git(repo, *args, tiempo=60):
    """(salió bien, texto). Nunca se queda esperando una contraseña."""
    entorno = dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    try:
        r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=tiempo, env=entorno)
    except (OSError, subprocess.TimeoutExpired) as x:
        return False, str(x)
    return r.returncode == 0, (r.stdout if r.returncode == 0 else r.stderr).strip()


def version(repo):
    ok, texto = git(repo, "log", "-1", "--format=%h · %cs")
    return texto if ok else "desconocida"


def novedades(repo):
    """Lista de cambios que hay en GitHub y no aquí; None si no se pudo consultar."""
    if not git(repo, "fetch", "--quiet")[0]: return None
    ok, texto = git(repo, "log", "--format=%s", "HEAD..@{upstream}")
    return texto.splitlines() if ok else None


def descargar(repo):
    """Solo avanza si no hay cambios propios que se puedan perder."""
    return git(repo, "pull", "--ff-only", "--quiet", tiempo=180)
