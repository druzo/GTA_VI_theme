# Tema Desktop GTA VI / Vice City (`GTA-VI-Vice`)

Transformação visual completa, reversível e auditada (WCAG 2.1 AA/AAA) inspirada em **GTA VI / Vice City** para Linux (Ubuntu 22.04, 24.04 e 26.04+ em sessões **GNOME** e **KDE Plasma**, X11 e Wayland).

---

## Sumário
- [Visão Geral e O Que Inclui](#visão-geral-e-o-que-inclui)
- [Pré-requisitos](#pré-requisitos)
- [Guia Passo a Passo de Instalação](#guia-passo-a-passo-de-instalação)
- [Ativação em Aplicativos Específicos](#ativação-em-aplicativos-específicos)
- [Validação Automatizada](#validação-automatizada)
- [Desinstalação e Rollback](#desinstalação-e-rollback)
- [Solução de Problemas Comuns](#solução-de-problemas-comuns)
- [Paleta Oficial e Contraste WCAG](#paleta-oficial-e-contraste-wcag)
- [Estrutura do Repositório](#estrutura-do-repositório)

---

## Visão Geral e O Que Inclui
1. **GTK3 Autocontido (`themes/GTA-VI-Vice/gtk-3.0/`)**: folha base escura e assets embutidos localmente (sem depender de `gresource://` externo) + `gtk-override.css` autônomo para compatibilidade total com pacotes **Host**, **Flatpak** e **Snap**.
2. **GTK4 & Libadwaita (`themes/GTA-VI-Vice/gtk-4.0/`)**: superfícies 100% sólidas e uniformizadas para janelas, menus, popovers, dropdowns, tooltips, sidebars, cards e dialogs.
3. **Qt5 / Qt6, KDE Plasma e qBittorrent (`themes/GTA-VI-Vice/qt/`)**: elimina transparências quebradas em Wayland via `libqgtk3.so` opaco, `~/.config/kdeglobals`, esquemas para `qt5ct`/`qt6ct` e blacklist de janelas Qt no `blur-my-shell`.
4. **Menu de Contexto do Firefox (`firefox/userChrome.css`)**: aplica automaticamente a **Opção A** (fundo sólido `#1E1E1E`, texto `#FFFFFF` e hover `#FF5F57` com texto `#0D0718`) em perfis Snap e nativos.
5. **Tema de Ícones HiDPI `GTA-VI-Vice` (`icons/GTA-VI-Vice/`)**: SVGs independentes (`@1x` e `@2x`) na paleta neon GTA VI para os itens da Dock e Lixeira (vazia/cheia), herdando pastas roxas `Sweet-Purple` e ícones `candy-icons`.
6. **GNOME Shell, Tela de Login GDM, Wallpapers 4K e Warp Terminal**: painel translúcido escuro com indicadores neon, tela de bloqueio/login customizada, wallpapers 4K (`wallpapers/`) e tema para o Warp (`warp/gta_vi_vice.yaml`).

---

## Pré-requisitos

### 1. Pacotes do Sistema (Ubuntu / Debian)
Instale as ferramentas básicas utilizadas pelos scripts de build, geração de wallpapers e integração GTK/GNOME:

```bash
sudo apt update
sudo apt install -y git python3 python3-gi python3-pil gir1.2-gtk-3.0 gir1.2-gtk-4.0 \
  gir1.2-gdkpixbuf-2.0 libglib2.0-bin imagemagick desktop-file-utils \
  gnome-shell-extensions gnome-shell-extension-manager yaru-theme-gtk
```

### 2. Tema Base de Ícones, Cursores e Fonte (Recomendado)
O tema de ícones `GTA-VI-Vice` atua como camada superior sobre o **Sweet-Purple** (pastas) e o **candy-icons** (demais aplicativos):

```bash
mkdir -p ~/.local/share/icons

# Ícones base candy-icons (sem gerar icon-theme.cache)
git clone --depth 1 https://github.com/EliverLara/candy-icons.git ~/.local/share/icons/candy-icons
```

Opcionais recomendados para experiência idêntica:
- **Cursor**: `Bibata-Modern-Ice` instalado em `~/.local/share/icons/Bibata-Modern-Ice` ou `/usr/share/icons/Bibata-Modern-Ice`.
- **Fonte Monoespaçada**: `JetBrainsMono Nerd Font` instalada em `~/.local/share/fonts/`.
- **Extensões GNOME Shell** (instaláveis pelo *Extension Manager*):
  - `User Themes` (`user-theme@gnome-shell-extensions.gcampax.github.com`) — necessária para aplicar o CSS do painel do GNOME Shell.
  - `Blur my Shell` (`blur-my-shell@aunetx`) — aplica desfoque no painel superior, Visão Geral e Dock.

---

## Guia Passo a Passo de Instalação

### 1. Clonar o Repositório (com Submódulos)
```bash
git clone --recurse-submodules https://github.com/druzo/GTA_VI_theme.git ~/GTA_VI_theme
cd ~/GTA_VI_theme

# Copiar as pastas Sweet-Purple do submódulo para ~/.local/share/icons (caso ainda não existam)
cp -rn assets/Sweet-folders/Sweet-Purple ~/.local/share/icons/
```

### 2. Executar o Instalador
Você pode escolher entre a instalação completa (que também estiliza a tela de login GDM usando `sudo`) ou a instalação apenas para o seu usuário (sem `sudo`):

**Opção 1 — Instalação Completa (Desktop + Tela de Login GDM):**
```bash
./install.sh
```

**Opção 2 — Instalação Somente no Espaço do Usuário (sem `sudo`):**
```bash
./install.sh --skip-gdm
```

> **Nota**: antes de sobrescrever configurações existentes (`settings.ini`, `kdeglobals`, `userChrome.css`/`user.js` do Firefox e atalhos `.desktop`), o `install.sh` salva backups automáticos na pasta local `backup/` para permitir reversão segura.

### 3. Aplicar Completamente na Sessão
- A maioria das alterações (GTK3, GTK4, GNOME Shell, Dock e ícones) entra em vigor imediatamente.
- **Reinicie o Firefox e o qBittorrent** caso estivessem abertos durante a instalação.
- Em sessões **Wayland**, recomenda-se encerrar a sessão e entrar novamente para atualizar janelas em execução e a tela GDM:
  ```bash
  gnome-session-quit --logout
  ```

---

## Ativação em Aplicativos Específicos

### Warp Terminal
O instalador copia automaticamente `gta_vi_vice.yaml` e a imagem de fundo para `~/.local/share/warp-terminal/themes/`. Para selecioná-lo no Warp:
1. Abra **Settings → Appearance → Themes**.
2. Selecione **GTA VI Vice City**.

### Aplicativos Qt5 / Qt6 (`qBittorrent`, `Okular`, `Kdenlive`, `VirtualBox`)
- **GNOME (Ubuntu padrão)** e **Flatpaks KDE**: funcionam automaticamente via `libqgtk3.so` e `~/.config/kdeglobals` já instalados pelo script.
- **Usuários de `qt5ct` / `qt6ct`**: abra `qt5ct` ou `qt6ct`, vá na aba **Aparência → Esquema de cores → Personalizado** e selecione `GTA-VI-Vice`.
- **KDE Plasma**: o instalador aplica automaticamente o esquema `GTA-VI-Vice` via `plasma-apply-colorscheme` (também selecionável em *Configurações do Sistema → Cores*).

### Telegram Desktop (Opcional)
Como o Telegram Desktop utiliza um motor próprio de temas:
1. Abra o Telegram em **Configurações → Configurações de Chat**.
2. Clique no menu **⋮ → Criar novo tema / Importar tema** (ou envie o arquivo para *Mensagens Salvas* e clique em **Aplicar tema**).
3. Selecione `themes/GTA-VI-Vice/telegram/gta-vi-vice.tdesktop-theme`.

---

## Validação Automatizada

Para confirmar que todas as folhas de estilo, contrastes WCAG, pacotes Snap/Flatpak e ícones HiDPI estão funcionando sem avisos no seu ambiente, execute:

```bash
python3 scripts/validate_theme.py
```

O script verifica automaticamente:
- Razões de contraste **WCAG 2.1 AA/AAA** nos 15 pares principais de cores.
- Opacidade sólida (`alpha == 1.0`) e ausência de `Gtk-WARNING` em todos os widgets base GTK3.
- Parsing sem erros em `themes/GTA-VI-Vice/gtk-4.0/gtk.css`.
- Carregamento limpo de `libqgtk3.so` + `kdeglobals` em apps Qt6 nativos e Flatpak (`qBittorrent`).
- Configuração do Firefox Snap (`settings.ini`, `gtk.css` sem imports externos e `userChrome.css`).
- Resolução e renderização real (`@1x` e `@2x`) dos ícones da Dock, Lixeira e pastas.

---

## Desinstalação e Rollback

Para remover os links simbólicos, overrides `.desktop`, personalizações do Firefox/Qt e restaurar os arquivos anteriores salvos em `backup/`:

```bash
# Reversão completa (incluindo tela de login GDM)
./rollback.sh

# Reversão apenas no espaço do usuário (sem sudo)
./rollback.sh --skip-gdm
```

Após o rollback, encerre a sessão e faça login novamente para recarregar o GNOME Shell.

---

## Solução de Problemas Comuns

- **Alguns ícones do `candy-icons` sumiram após rodar utilitários de terceiros**:
  Nunca execute `gtk-update-icon-cache` dentro de `~/.local/share/icons/candy-icons`, `Sweet-Purple` ou `GTA-VI-Vice`. Como o `candy-icons` utiliza milhares de SVGs simbólicos, o cache binário do GTK descarta SVGs linkados no GNOME Shell. Caso ocorra, basta rodar `./install.sh --skip-gdm` (que remove arquivos `icon-theme.cache` indevidos automaticamente).
- **Menu de contexto do Firefox não mudou**:
  Certifique-se de fechar todas as janelas do Firefox (`killall firefox` ou fechar pelo menu) e abri-lo novamente — o Firefox lê `user.js` e `chrome/userChrome.css` apenas na inicialização do perfil.
- **Ícone de um aplicativo aberto na Dock ainda aparece antigo**:
  Aplicativos Snap iniciados antes da criação do override em `~/.local/share/applications/` podem manter a referência antiga em memória no Wayland até que o aplicativo seja fechado/reaberto ou a sessão seja reiniciada.

---

## Paleta Oficial e Contraste WCAG
- **Fundo Janela / Obsidian**: `#0D0718` com texto `#F5EFFA` (**17.54:1** — AAA)
- **Fundo Listas / Base**: `#110920` com texto `#F5EFFA` (**17.17:1** — AAA)
- **Headerbar / Barra Superior**: `#160B29` com texto `#F5EFFA` (**16.71:1** — AAA)
- **Sidebar**: `#120824` com texto `#EDE4F7` (**15.69:1** — AAA)
- **Popovers / Cards / Dialogs**: `#190D30` / `#201138` / `#160B2A` (100% opacos)
- **Destaques Neon**: Rosa `#FF4FA3`, Laranja `#FF8A3D`, Roxo `#7C3AED` / `#6D28D9` e Ciano `#00E5FF`
- **Seleção e Ação Primária**: `#C81E68` com texto `#FFFFFF` (**5.47:1** — AA)
- **Menu Contextual (Opção A)**:
  - Normal: `#1E1E1E` com texto `#FFFFFF` (**16.67:1** — AAA)
  - Hover / Selecionado: `#FF5F57` com texto `#0D0718` (**6.62:1** — AA)
  - Desabilitado: `#1E1E1E` com texto `#9A9AA2` (**5.97:1** — AA)

---

## Estrutura do Repositório
- `install.sh` / `rollback.sh`: scripts principais de instalação e restauração.
- `themes/GTA-VI-Vice/`: temas `gnome-shell`, `gtk-3.0`, `gtk-4.0`, `qt` (`kdeglobals` + `GTA-VI-Vice.conf`) e `telegram`.
- `icons/GTA-VI-Vice/`: tema de ícones HiDPI `@1x`/`@2x` para Dock, aplicativos e Lixeira.
- `firefox/userChrome.css`: folha de estilo para os menus contextuais do Firefox.
- `gtk-settings/settings.ini`: configuração XDG de tema escuro para GTK3/GTK4 e Snaps.
- `warp/gta_vi_vice.yaml`: tema de cores para o Warp Terminal.
- `wallpapers/`: papéis de parede 4K (`vice-sunset-4k.png`, `vice-night-4k.png`) e background do Warp.
- `gdm/`: recursos e binário `.gresource` para a tela de login GDM.
- `scripts/`: geradores (`build_gtk3_theme.py`, `build_gta_icons.py`, `build_gdm_theme.py`, `generate_wallpapers.py`) e validador (`validate_theme.py`).
