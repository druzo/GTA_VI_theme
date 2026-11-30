# Tema Desktop GTA VI / Vice City (`GTA-VI-Vice`)

![Versão](https://img.shields.io/badge/release-v1.0.0-FF4FA3?style=flat-square)
![Plataforma](https://img.shields.io/badge/Linux-Ubuntu%2022.04%20%7C%2024.04%20%7C%2026.04%2B-00E5FF?style=flat-square)
![Desktop](https://img.shields.io/badge/DE-GNOME%2042--50%2B%20%7C%20KDE%20Plasma%205%2F6-7C3AED?style=flat-square)
![Contraste](https://img.shields.io/badge/WCAG%202.1-AA%20%2F%20AAA-00E5A3?style=flat-square)

Suíte completa, reversível e auditada (**WCAG 2.1 AA/AAA**) inspirada na estética neon de **GTA VI / Vice City** para desktops Linux — cobrindo **GNOME Shell**, **GTK3**, **GTK4 / Libadwaita**, **Qt5 / Qt6**, **KDE Plasma**, **Firefox**, **qBittorrent**, **Warp Terminal**, **Telegram Desktop**, **GDM** e **ícones HiDPI (`@1x` e `@2x`)**.

---

## Sumário
- [Visão Geral do Tema](#visão-geral-do-tema)
- [Requisitos do Sistema](#requisitos-do-sistema)
- [Dependências por Distribuição](#dependências-por-distribuição)
- [Instruções de Instalação](#instruções-de-instalação)
  - [Método A: Instalação Rápida via Release (Recomendado)](#método-a-instalação-rápida-via-release-recomendado)
  - [Método B: Instalação via Git (com Submódulos)](#método-b-instalação-via-git-com-submódulos)
- [Configuração em Aplicativos Específicos](#configuração-em-aplicativos-específicos)
- [Validação Automatizada](#validação-automatizada)
- [Desinstalação e Rollback](#desinstalação-e-rollback)
- [Solução de Problemas Comuns](#solução-de-problemas-comuns)
- [Paleta Oficial e Contraste WCAG](#paleta-oficial-e-contraste-wcag)
- [Estrutura do Repositório e Changelog](#estrutura-do-repositório-e-changelog)

---

## Visão Geral do Tema
1. **GTK3 Autocontido (`themes/GTA-VI-Vice/gtk-3.0/`)**: folha escura base e 126 assets extraídos localmente (sem depender de `resource:///` externo) + `gtk-override.css` autônomo para compatibilidade total com pacotes **nativos**, **Flatpak** e **Snap**.
2. **GTK4 & Libadwaita (`themes/GTA-VI-Vice/gtk-4.0/`)**: superfícies 100% sólidas e uniformizadas para janelas, menus contextuais, popovers, dropdowns, tooltips, sidebars, cards e dialogs.
3. **Qt5 / Qt6, KDE Plasma e qBittorrent (`themes/GTA-VI-Vice/qt/`)**: elimina transparências quebradas em Wayland via `libqgtk3.so` opaco, `~/.config/kdeglobals`, paletas `GTA-VI-Vice.conf` (`qt5ct`/`qt6ct`) e proteção automática no `blur-my-shell`.
4. **Menu de Contexto do Firefox (`firefox/userChrome.css`)**: aplica automaticamente a **Opção A** (fundo sólido `#1E1E1E`, texto `#FFFFFF` e hover `#FF5F57` com texto `#0D0718`) em perfis Snap e nativos.
5. **Tema de Ícones HiDPI `GTA-VI-Vice` (`icons/GTA-VI-Vice/`)**: 146 SVGs independentes (`@1x` e `@2x`) na paleta neon GTA VI para os itens da Dock e Lixeira (vazia/cheia), herdando pastas roxas `Sweet-Purple` e ícones `candy-icons`.
6. **GNOME Shell, Tela de Login GDM, Wallpapers 4K e Warp Terminal**: painel translúcido com indicadores neon, tela de login GDM customizada, papéis de parede 4K procedurais (`wallpapers/`) e tema para o Warp (`warp/gta_vi_vice.yaml`).

---

## Requisitos do Sistema

| Componente | Especificação Mínima / Suportada | Observações |
| :--- | :--- | :--- |
| **Sistema Operacional** | Ubuntu **22.04 LTS**, **24.04 LTS**, **26.04+** | Compatível também com Debian 12+, Pop!_OS, Fedora 40+ e Arch Linux |
| **Ambiente Gráfico (DE)** | **GNOME 42 a 50+** ou **KDE Plasma 5.27 / 6.x** | Estilização de Shell/Dock/GDM ativa apenas em sessões GNOME |
| **Servidor Gráfico** | **Wayland** (recomendado) ou **X11** | Totalmente livre de vazamentos de canal alfa em superfícies Wayland EGL |
| **Resolução / Escala** | **1080p (`@1x`)** até **4K / 6K HiDPI (`@2x` 200%)** | Diretórios de ícones escaláveis dedicados para `Scale=1` e `Scale=2` |
| **Toolkits Suportados** | **GTK 3.24+**, **GTK 4.10+ / Libadwaita**, **Qt 5.15+ / Qt 6.4+** | Suporte integrado a aplicativos nativos, **Flatpak** e **Snap** |
| **Python & Utilitários** | **Python 3.10+**, `bash`, `glib-compile-resources`, `magick` | Necessários para os scripts de build, geração 4K e validação |
| **Permissões** | Usuário comum (ou `sudo` **opcional** apenas para o GDM) | Use `--skip-gdm` para instalar 100% sem privilégios de administrador |
| **Espaço em Disco** | ~50 MB livres em `$HOME` | Inclui tema completo, wallpapers 4K, ícones base e backups locais |

---

## Dependências por Distribuição

### 1. Pacotes do Sistema

**Ubuntu / Debian / Pop!_OS:**
```bash
sudo apt update
sudo apt install -y git curl tar python3 python3-gi python3-pil \
  gir1.2-gtk-3.0 gir1.2-gtk-4.0 gir1.2-gdkpixbuf-2.0 libglib2.0-bin \
  imagemagick desktop-file-utils qt5-gtk-platformtheme qt6-gtk-platformtheme \
  gnome-shell-extensions gnome-shell-extension-manager yaru-theme-gtk
```

**Fedora:**
```bash
sudo dnf install -y git curl tar python3 python3-gobject python3-pillow \
  gtk3 gtk4 gdk-pixbuf2 glib2-devel ImageMagick desktop-file-utils \
  gnome-extensions-app
```

**Arch Linux:**
```bash
sudo pacman -S --needed git curl tar python python-gobject python-pillow \
  gtk3 gtk4 gdk-pixbuf2 glib2 imagemagick desktop-file-utils
```

### 2. Ícones Base, Cursores, Fontes e Extensões GNOME (Recomendado)

O tema de ícones `GTA-VI-Vice` funciona como camada superior sobre o **Sweet-Purple** (pastas) e o **candy-icons** (demais aplicativos do sistema):

```bash
mkdir -p ~/.local/share/icons

# Clonar o pacote base candy-icons (não gere icon-theme.cache nele)
git clone --depth 1 https://github.com/EliverLara/candy-icons.git ~/.local/share/icons/candy-icons
```

Componentes opcionais para reproduzir 100% do visual de referência:
- **Tema de Cursor**: `Bibata-Modern-Ice` em `~/.local/share/icons/Bibata-Modern-Ice` ou `/usr/share/icons/Bibata-Modern-Ice`.
- **Fonte Monoespaçada**: `JetBrainsMono Nerd Font` em `~/.local/share/fonts/`.
- **Extensões do GNOME Shell** (instale pelo aplicativo *Extension Manager*):
  - `User Themes` (`user-theme@gnome-shell-extensions.gcampax.github.com`) — habilita o CSS customizado do GNOME Shell.
  - `Blur my Shell` (`blur-my-shell@aunetx`) — aplica efeito glassmorphism no painel superior, Visão Geral e Dock.

---

## Instruções de Instalação

### Método A: Instalação Rápida via Release (Recomendado)
O pacote `.tar.gz` oficial da Release já inclui todos os assets e pastas `Sweet-Purple` prontos para uso:

```bash
# 1. Baixar e extrair a versão v1.0.0
curl -fL https://github.com/druzo/GTA_VI_theme/releases/download/v1.0.0/GTA-VI-Vice-Theme-v1.0.0.tar.gz -o /tmp/gta-vi-theme.tar.gz
tar -xzf /tmp/gta-vi-theme.tar.gz -C ~
cd ~/GTA_VI_theme

# 2. Instalar pastas Sweet-Purple (caso ainda não estejam em ~/.local/share/icons)
mkdir -p ~/.local/share/icons
cp -rn assets/Sweet-folders/Sweet-Purple ~/.local/share/icons/

# 3. Executar o instalador completo (com tela de login GDM — pede sudo na etapa final)
./install.sh

# OU instalar apenas no espaço do usuário (sem sudo):
# ./install.sh --skip-gdm
```

### Método B: Instalação via Git (com Submódulos)
Ideal caso queira receber atualizações futuras diretamente com `git pull`:

```bash
# 1. Clonar o repositório incluindo o submódulo Sweet-folders
git clone --recurse-submodules https://github.com/druzo/GTA_VI_theme.git ~/GTA_VI_theme
cd ~/GTA_VI_theme

# 2. Instalar pastas Sweet-Purple
mkdir -p ~/.local/share/icons
cp -rn assets/Sweet-folders/Sweet-Purple ~/.local/share/icons/

# 3. Aplicar o tema
./install.sh          # Completo (inclui GDM)
# ./install.sh --skip-gdm  # Alternativa sem sudo
```

### Pós-Instalação
- O instalador cria backups automáticos das suas configurações anteriores em `~/GTA_VI_theme/backup/`.
- **Feche e reabra o Firefox e o qBittorrent** caso estivessem em execução durante a instalação.
- Em sessões **Wayland**, encerre a sessão e entre novamente para renovar ícones de aplicativos em execução e ativar o GDM:
  ```bash
  gnome-session-quit --logout
  ```

---

## Configuração em Aplicativos Específicos

### Warp Terminal
Os arquivos `gta_vi_vice.yaml` e `vice-warp-bg.jpg` são instalados automaticamente em `~/.local/share/warp-terminal/themes/`.
1. No Warp, abra **Settings → Appearance → Themes**.
2. Selecione **GTA VI Vice City**.

### Aplicativos Qt5 / Qt6 (`qBittorrent`, `Okular`, `Kdenlive`, `Qt Creator`, `VirtualBox`)
- **GNOME (padrão Ubuntu) e Flatpaks KDE**: aplicam as cores sólidas automaticamente via `libqgtk3.so` e `~/.config/kdeglobals`.
- **Ambientes com `qt5ct` / `qt6ct`**: abra `qt5ct` ou `qt6ct` → **Aparência → Esquema de cores → Personalizado** → selecione `GTA-VI-Vice`.
- **KDE Plasma**: aplicado automaticamente via `plasma-apply-colorscheme GTA-VI-Vice` (ou em *Configurações do Sistema → Cores*).

### Telegram Desktop (Opcional)
1. Abra o Telegram em **Configurações → Configurações de Chat**.
2. No menu **⋮**, clique em **Importar tema** (ou envie o arquivo para *Mensagens Salvas* e clique em **Aplicar tema**).
3. Selecione `~/GTA_VI_theme/themes/GTA-VI-Vice/telegram/gta-vi-vice.tdesktop-theme`.

---

## Validação Automatizada

Execute a suíte de verificação para testar matematicamente o contraste WCAG, a opacidade dos widgets GTK3/GTK4, a integração Flatpak/Snap e a renderização dos ícones em `@1x` e `@2x`:

```bash
python3 scripts/validate_theme.py
```

---

## Desinstalação e Rollback

Para remover todos os links simbólicos, overrides `.desktop`, configurações de Firefox/Qt e restaurar exatamente o estado salvo em `backup/`:

```bash
# Reversão completa (incluindo tela de login GDM)
./rollback.sh

# Reversão apenas no espaço do usuário (sem sudo)
./rollback.sh --skip-gdm
```

Em seguida, encerre a sessão e faça login novamente.

---

## Solução de Problemas Comuns

- **Ícones do `candy-icons` desapareceram após usar ferramentas externas**:
  Não execute `gtk-update-icon-cache` em `~/.local/share/icons/candy-icons`, `Sweet-Purple` ou `GTA-VI-Vice` — o cache binário do GTK descarta SVGs simbólicos no `StIconTheme` do GNOME Shell. Para corrigir imediatamente, basta reexecutar `./install.sh --skip-gdm`.
- **Menu contextual do Firefox continua com a cor padrão**:
  Feche todas as janelas do Firefox (`killall firefox`) e abra-o novamente; o `user.js` e `chrome/userChrome.css` são carregados na inicialização do navegador.
- **Erro `magick: command not found` no Ubuntu 22.04 / 24.04**:
  Certifique-se de instalar o pacote `imagemagick`; os arquivos 4K pré-renderizados já acompanham `wallpapers/` caso deseje comentar a regeneração.

---

## Paleta Oficial e Contraste WCAG

| Superfície / Elemento | Cor de Fundo | Cor do Texto | Razão de Contraste | Nível WCAG 2.1 |
| :--- | :--- | :--- | :--- | :--- |
| **Janela Principal (Obsidian)** | `#0D0718` | `#F5EFFA` | **17.54:1** | AAA |
| **Listas / Views / Entradas** | `#110920` | `#F5EFFA` | **17.17:1** | AAA |
| **Headerbar / Tooltips** | `#160B29` | `#F5EFFA` | **16.71:1** | AAA |
| **Sidebar** | `#120824` | `#EDE4F7` | **15.69:1** | AAA |
| **Cards / Popovers / Dialogs** | `#201138` / `#190D30` / `#160B2A` | `#F5EFFA` | **15.52:1 – 16.68:1** | AAA |
| **Seleção & Botão Primário** | `#C81E68` | `#FFFFFF` | **5.47:1** | AA |
| **Menu Contextual — Normal** | `#1E1E1E` | `#FFFFFF` | **16.67:1** | AAA |
| **Menu Contextual — Hover** | `#FF5F57` | `#0D0718` | **6.62:1** | AA |
| **Menu Contextual — Desabilitado** | `#1E1E1E` | `#9A9AA2` | **5.97:1** | AA |

---

## Estrutura do Repositório e Changelog
- `install.sh` / `rollback.sh`: instalador multi-ambiente e script de reversão segura.
- `CHANGELOG.md`: histórico detalhado de versões e template para futuras melhorias.
- `themes/GTA-VI-Vice/`: temas `gnome-shell`, `gtk-3.0`, `gtk-4.0`, `qt` e `telegram`.
- `icons/GTA-VI-Vice/`: tema de ícones neon HiDPI (`@1x` e `@2x`).
- `firefox/userChrome.css`: customização WCAG para menus do Firefox.
- `gtk-settings/settings.ini`: configuração escura XDG para GTK3/GTK4 e Snaps.
- `warp/gta_vi_vice.yaml`: tema para o Warp Terminal.
- `wallpapers/` & `gdm/`: papéis de parede 4K e tema `.gresource` do GDM.
- `scripts/`: scripts de build (`build_gtk3_theme.py`, `build_gta_icons.py`, `build_gdm_theme.py`, `generate_wallpapers.py`) e auditoria (`validate_theme.py`).
