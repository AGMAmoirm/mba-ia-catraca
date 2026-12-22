# Funções usadas pelos contratos docs/F*/contrato.md (bash ou zsh, só curl e sed).
# Uso, na raiz do repositório e com a stack no ar (node run.mjs up):  . docs/contrato.sh
WEB=${WEB:-http://127.0.0.1:${PORT:-8408}}
API=${API:-$WEB}
KEY=${KEY:-${PARTNER_API_KEY:-parceiro-local-08}}
JAR=${JAR:-${TMPDIR:-/tmp}/catraca-contrato}
mkdir -p "$JAR" && : > "$JAR/anon"
# Data de início com 31 dias de folga (GNU date ou BSD/macOS date).
DATA=$(date -d '+31 days' +%Y-%m-%dT20:00 2>/dev/null || date -v+31d +%Y-%m-%dT20:00)

# entrar PERFIL: login de a, b ou p da seed; imprime o status HTTP (302 = sessão aberta).
entrar() { curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' -c "$JAR/$1" \
  -d "email=$1@example.com" -d 'password=Catraca!08' "$WEB/entrar"; }
# conta PERFIL [curl -d ...]: cadastra participante novo com e-mail único; imprime o status.
conta() { p=$1; shift; curl -s -o /dev/null -w '%{http_code}\n' -c "$JAR/$p" -d "name=$p" \
  -d "email=$p.$(date +%s)$RANDOM@example.com" -d password=demo "$@" "$WEB/conta"; }
# st PERFIL [args do curl] URL: status HTTP da requisição com a sessão do perfil (anon = visitante).
st() { p=$1; shift; curl -s -o /dev/null -w '%{http_code}\n' -b "$JAR/$p" -c "$JAR/$p" "$@"; }
# pg PERFIL URL: HTML da página com a sessão do perfil.
pg() { curl -s -b "$JAR/$1" -c "$JAR/$1" "$2"; }
# criar PERFIL NOME LOTACAO PRECO [INICIO]: cria rascunho e imprime a URL da página de gestão.
criar() { curl -s -o /dev/null -w '%{redirect_url}\n' -b "$JAR/$1" -d "name=$2" \
  -d "startsAt=${5:-$DATA}" -d venue=Teatro -d "capacity=$3" -d "price=$4" "$WEB/gestao"; }
# editar PERFIL URL NOME LOTACAO PRECO: salva a edição; imprime o status (302 aceito, 422 recusado).
editar() { st "$1" -d "name=$3" -d "startsAt=$DATA" -d venue=Teatro -d "capacity=$4" -d "price=$5" "$2"; }
# painel PERFIL URL: os seis números do painel em uma linha.
painel() { pg "$1" "$2" | sed -n 's/.*<p>\([^<]*\) <strong>\([^<]*\)<\/strong>.*/\1=\2/p' | paste -sd' ' -; }
# checkin PERFIL URL CODIGO: mensagem exibida após o check-in.
checkin() { st "$1" -d "code=$3" "$2/entrada" >/dev/null
  pg "$1" "$2" | sed -n 's/.*<p role="alert">\([^<]*\)<\/p>.*/\1/p'; }
# http [args do curl] URL: corpo e status HTTP em uma linha.
http() { r=$(curl -s -w ' %{http_code}' "$@"); printf '%s' "$r" | tr -d '\n'; echo; }
# api [args do curl] URL: o mesmo, com a chave de parceiro do README.
api() { http -H "X-Api-Key: $KEY" "$@"; }
# comprar EVENTO CARTAO [EMAIL]: compra pela API de parceiros.
comprar() { api -H 'Content-Type: application/json' \
  -d "{\"buyerEmail\":\"${3:-contrato@example.com}\",\"cardNumber\":\"$2\"}" "$API/api/partner/events/$1/purchases"; }
# ingresso TICKET: consulta pela API.
ingresso() { api "$API/api/partner/tickets/$1"; }
# evento ID: objeto do evento na listagem da API (vazio se não estiver à venda).
evento() { api "$API/api/partner/events" | grep -o "{[^}]*\"$1\"[^}]*}"; }
# campo NOME: extrai um campo do JSON lido da entrada padrão.
campo() { sed -n "s/.*\"$1\": *\"\{0,1\}\([^\",}]*\).*/\1/p"; }
