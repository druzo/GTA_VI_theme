# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Versionamento Semântico (SemVer)](https://semver.org/lang/pt-BR/).

---

## [Não Lançado]

> Utilize as subseções abaixo para registrar melhorias em andamento antes de fechar uma nova tag de versão (`vX.Y.Z`).

### Adicionado
- *(Novos temas de aplicativos, wallpapers, variantes claras/escuras ou novos ícones)*

### Alterado
- *(Ajustes de paleta, espaçamentos, contrastes ou refatorações de scripts)*

### Corrigido
- *(Correções visuais em versões futuras do GNOME, KDE Plasma, GTK, Qt, Flatpak ou Snap)*

### Removido
- *(Regras legadas ou assets descontinuados)*

---

## [1.0.0] - 2026-11-30

Lançamento oficial estável da suíte completa **GTA-VI-Vice** para desktops Linux (Ubuntu 22.04, 24.04 e 26.04+ em sessões GNOME e KDE Plasma, X11 e Wayland).

### Adicionado
- **Base GTK3 Autocontida (`scripts/build_gtk3_theme.py` & `themes/GTA-VI-Vice/gtk-3.0/`)**:
  - Extração local de `yaru-base.css` e 126 `assets/` sem dependência de `resource:///` externo, garantindo funcionamento idêntico no host e em sandboxes Flatpak.
  - Folha autônoma `gtk-override.css` (sem `@import` externo) e template `gtk-settings/settings.ini` para compatibilidade nativa com aplicativos Snap.
- **Tema de Ícones HiDPI `GTA-VI-Vice` (`scripts/build_gta_icons.py` & `icons/GTA-VI-Vice/`)**:
  - 146 SVGs independentes (zero symlinks) com diretórios `@1x` e `@2x` (`Scale=2`) na paleta neon GTA VI (`#FF8A3D`, `#FF4FA3`, `#7C3AED`, `#00E5FF`).
  - Ícones dedicados para todos os itens da Dock e sistema: Firefox, Thunderbird, Arquivos (Nautilus), Centro de Aplicativos, Warp Terminal, Terminal (Ptyxis), Ajuda (Yelp), Recursos, Bitwarden, Configurações, qBittorrent, VSCode, Telegram e Lixeira (vazia e cheia), herdando pastas `Sweet-Purple` e `candy-icons`.
- **Integração Qt5 / Qt6 & KDE Plasma (`themes/GTA-VI-Vice/qt/`)**:
  - Esquema de cores sólido `kdeglobals` (compatível com KDE Plasma, Kdenlive, Okular e Flatpaks `org.kde.Platform`).
  - Paleta de 21 papéis `GTA-VI-Vice.conf` (`0xff` opaco) para `qt5ct` e `qt6ct`.
- **Menu de Contexto do Firefox — Opção A (`firefox/userChrome.css`)**:
  - Estilização automática em perfis Snap e nativos com fundo `#1E1E1E`, texto `#FFFFFF` (contraste **16.67:1** — WCAG AAA), hover `#FF5F57` com texto `#0D0718` (**6.62:1** — WCAG AA) e itens desabilitados `#9A9AA2` (**5.97:1** — WCAG AA).
- **Extras do Ecossistema**:
  - Tema para Warp Terminal (`warp/gta_vi_vice.yaml`) com imagem de fundo dedicada.
  - Tema nativo opcional para Telegram Desktop (`themes/GTA-VI-Vice/telegram/gta-vi-vice.tdesktop-theme`).
  - Gerador procedural de wallpapers 4K (`scripts/generate_wallpapers.py` -> `vice-sunset-4k.png` e `vice-night-4k.png`).
  - Compilador de tela de login GDM (`scripts/build_gdm_theme.py` -> `gdm/gta-vi-gdm-theme.gresource`).
  - Suíte automatizada de auditoria e testes (`scripts/validate_theme.py`) cobrindo contraste WCAG 2.1, opacidade GTK3, sintaxe GTK4, Qt6/Flatpak, Firefox Snap e resolução raster de ícones `@1x`/`@2x`.
  - Documentação completa de pré-requisitos, instalação, uso, troubleshooting e rollback em `README.md`.

### Alterado
- **GTK4 & Libadwaita (`themes/GTA-VI-Vice/gtk-4.0/gtk.css`)**:
  - Substituição de superfícies translúcidas (`card_bg_color`) por cores sólidas (`#201138`) e padronização de bordas, sombras, menus contextuais, popovers, dropdowns, tooltips, sidebars, dialogs e scrollbars.
- **Auditoria de Contraste WCAG AA em Seleções e Botões Primários**:
  - Ajuste de fundos de seleção e ação primária com texto branco (`#FFFFFF`) de `#FF4FA3` (3.04:1) para `#C81E68` (**5.47:1** — WCAG AA) em GTK3, GTK4, GNOME Shell e GDM, preservando `#FF4FA3` e `#00E5FF` nos acentos neon, bordas e indicadores.
- **Scripts de Instalação e Reversão (`install.sh` & `rollback.sh`)**:
  - Suporte à flag `--skip-gdm` para execução sem `sudo`, verificação segura de chaves `gsettings` entre Ubuntu 22.04/24.04/26.04+, detecção de sessão GNOME/KDE, recarregamento automático da `ubuntu-dock` e backup reversível em `backup/`.

### Corrigido
- **Transparência quebrada no qBittorrent (Wayland / Ubuntu)**:
  - Corrigida a falha de importação do `gtk.gresource` no GTK3 que fazia o `libqgtk3.so` repassar cores `rgba(0, 0, 0, 0)` ao `QPalette` do Qt6.
  - Desativado o blur de janelas de aplicativos no `blur-my-shell` com inclusão de aplicativos Qt na `blacklist`.
- **Baixo contraste nos menus do Firefox Snap**:
  - Corrigido o symlink quebrado de `settings.ini` no sandbox Snap e removidas dependências externas do override de usuário GTK3.
- **Preservação de SVGs simbólicos no `candy-icons`**:
  - Evitada a geração de `icon-theme.cache` sobre temas SVG com symlinks (que ocultava 1.428 ícones no `StIconTheme` do GNOME Shell) e aplicados overrides `.desktop` limpos em `~/.local/share/applications/`.

---

[Não Lançado]: https://github.com/druzo/GTA_VI_theme/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/druzo/GTA_VI_theme/releases/tag/v1.0.0
