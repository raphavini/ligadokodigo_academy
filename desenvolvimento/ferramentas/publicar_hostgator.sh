#!/usr/bin/env bash
# Publica somente o artefato validado; mantém mídias e outros arquivos remotos.
set -euo pipefail

for name in DEPLOY_PATH SSH_HOST SSH_PORT SSH_USER SSH_PRIVATE_KEY; do
  if [[ -z "${!name:-}" ]]; then
    echo "Configure o secret $name em Settings > Secrets and variables > Actions." >&2
    exit 1
  fi
done

# O destino deve ser uma pasta do usuário no cPanel. A lista de caracteres
# também impede que os valores sejam interpretados como comandos remotos.
DEPLOY_PATH="${DEPLOY_PATH%/}"
if [[ ! "$DEPLOY_PATH" =~ ^/home[0-9]*/[a-zA-Z0-9_-]+/[a-zA-Z0-9_./-]+$ ]] ||
   [[ "/$DEPLOY_PATH/" == *"/../"* || "/$DEPLOY_PATH/" == *"/./"* || "$DEPLOY_PATH" == *"//"* ]]; then
  echo "DEPLOY_PATH deve ser uma subpasta absoluta de /home/USUARIO ou /home2/USUARIO, sem espaços ou segmentos . e ..." >&2
  exit 1
fi
if [[ ! "$SSH_HOST" =~ ^[a-zA-Z0-9][a-zA-Z0-9.:-]*$ ]] ||
   [[ ! "$SSH_USER" =~ ^[a-zA-Z0-9_][a-zA-Z0-9_.-]*$ ]] ||
   [[ ! "$SSH_PORT" =~ ^[0-9]{1,5}$ ]] ||
   (( 10#$SSH_PORT < 1 || 10#$SSH_PORT > 65535 )); then
  echo "SSH_HOST, SSH_USER ou SSH_PORT inválido." >&2
  exit 1
fi

site_dir="${1:?Informe a pasta do artefato validado.}"
for entry in index.html .nojekyll assets cursos; do
  if [[ ! -e "$site_dir/$entry" ]]; then
    echo "Artefato incompleto: falta $entry." >&2
    exit 1
  fi
done
# A lista permitida impede o envio acidental de fontes e metadados do Git.
for entry in "$site_dir"/* "$site_dir"/.[!.]* "$site_dir"/..?*; do
  [[ -e "$entry" ]] || continue
  case "${entry##*/}" in
    index.html|.nojekyll|assets|cursos) ;;
    *) echo "Arquivo inesperado na raiz do artefato." >&2; exit 1 ;;
  esac
done

work_dir="$(mktemp -d)"
cleanup() {
  if [[ -n "${SSH_AGENT_PID:-}" ]]; then
    ssh-agent -k > /dev/null 2>&1 || true
  fi
  rm -rf -- "$work_dir"
}
trap cleanup EXIT

key_file="$work_dir/deploy_key"
printf '%s\n' "$SSH_PRIVATE_KEY" > "$key_file"
chmod 600 "$key_file"
eval "$(ssh-agent -s)" > /dev/null
if [[ -n "${SSH_PASSPHRASE:-}" ]]; then
  askpass_file="$work_dir/askpass"
  printf '%s\n' '#!/bin/sh' 'printf "%s\n" "$SSH_PASSPHRASE"' > "$askpass_file"
  chmod 700 "$askpass_file"
  SSH_ASKPASS="$askpass_file" SSH_ASKPASS_REQUIRE=force DISPLAY=:0 ssh-add "$key_file" < /dev/null
else
  ssh-add "$key_file" < /dev/null
fi

known_hosts="$work_dir/known_hosts"
if [[ -n "${SSH_KNOWN_HOSTS:-}" ]]; then
  printf '%s\n' "$SSH_KNOWN_HOSTS" > "$known_hosts"
else
  # Mesmo mecanismo de descoberta já utilizado no Caminho de Santos.
  ssh-keyscan -T 10 -p "$SSH_PORT" "$SSH_HOST" > "$known_hosts"
fi
chmod 600 "$known_hosts"

# O tar inclui .nojekyll. A extração sobrescreve somente os arquivos enviados:
# não remove MP3/M4A, .htaccess ou outros arquivos existentes na hospedagem.
tar -C "$site_dir" -cf - . | ssh \
  -p "$SSH_PORT" \
  -o BatchMode=yes \
  -o ConnectTimeout=20 \
  -o StrictHostKeyChecking=yes \
  -o "UserKnownHostsFile=$known_hosts" \
  "$SSH_USER@$SSH_HOST" \
  "mkdir -p '$DEPLOY_PATH' && tar -xf - -C '$DEPLOY_PATH'"

echo "Publicação da Academy na HostGator concluída."
