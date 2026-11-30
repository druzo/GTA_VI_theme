# Tema Desktop GTA VI / Vice City (`GTA-VI-Vice`)

Transformação visual completa, reversível e auditada (WCAG 2.1 AA/AAA) inspirada em **GTA VI / Vice City** para Linux (Ubuntu 22.04, 24.04 e 26.04+ em sessões **GNOME** e **KDE Plasma**, X11 e Wayland).

## Paleta Oficial do Tema
- **Fundo Janela / Obsidian**: `#0D0718` (texto `#F5EFFA` — contraste **17.54:1**)
- **Fundo Listas / Base**: `#110920` (texto `#F5EFFA` — contraste **17.17:1**)
- **Headerbar / Barra Superior**: `#160B29` (texto `#F5EFFA` — contraste **16.71:1**)
- **Sidebar**: `#120824` (texto `#EDE4F7` — contraste **15.69:1**)
- **Popovers / Cards / Dialogs**: `#190D30` / `#201138` / `#160B2A` (100% opacos)
- **Destaques Neon**: Rosa GTA VI `#FF4FA3`, Laranja Pôr do Sol `#FF8A3D`, Roxo Vice `#7C3AED` / `#6D28D9` e Ciano Neon `#00E5FF`
- **Seleção e Ação Primária (WCAG AA)**: `#C81E68` com texto `#FFFFFF` (**5.47:1**)
- **Menus Contextuais (Opção A — WCAG AAA/AA)**:
  - Fundo sólido: `#1E1E1E` com texto `#FFFFFF` (**16.67:1** AAA)
  - Hover / Selecionado: `#FF5F57` com texto `#0D0718` (**6.62:1** AA)
  - Item desabilitado: `#9A9AA2` sobre `#1E1E1E` (**5.97:1** AA)

## O Que Foi Customizado e Corrigido
1. **GTK3 Autocontido (`themes/GTA-VI-Vice/gtk-3.0/`)**:
   - `scripts/build_gtk3_theme.py` extrai `yaru-base.css` e `assets/` localmente sem depender de `gresource://` externo, funcionando no host e dentro de Flatpaks.
   - `gtk-override.css` autônomo (sem `@import`) instalado em `~/.config/gtk-3.0/gtk.css` + `gtk-settings/settings.ini` para compatibilidade total com pacotes Snap.
   - Superfícies 100% opacas (`alpha = 1.0`), eliminando vazamentos de transparência em Wayland.
2. **GTK4 & Libadwaita (`themes/GTA-VI-Vice/gtk-4.0/`)**:
   - Variáveis `@define-color` e `:root` (`--*`) sólidas e uniformizadas para menus contextuais, popovers, dropdowns, tooltips, sidebars, cards, dialogs, botões, campos de entrada e barras de rolagem.
3. **Qt5 / Qt6, KDE e qBittorrent (`themes/GTA-VI-Vice/qt/`)**:
   - Correção definitiva da transparência quebrada no `qBittorrent` (Flatpak e nativo) via paleta GTK3 opaca para `libqgtk3.so` + `~/.config/kdeglobals` sólido + esquemas `GTA-VI-Vice.conf` para `qt5ct`/`qt6ct`.
   - Proteção no `blur-my-shell` desativando blur de janelas de aplicativos e incluindo apps Qt (`qBittorrent`, `VirtualBox`, `Kdenlive`, `Qt Creator`, `Telegram`) na `blacklist`.
   - Tema nativo opcional para Telegram Desktop em `themes/GTA-VI-Vice/telegram/gta-vi-vice.tdesktop-theme`.
4. **Menu de Contexto do Firefox (`firefox/userChrome.css`)**:
   - Aplicação automática da Opção A (`#1E1E1E` / `#FFFFFF` / hover `#FF5F57` com `#0D0718`) via `chrome/userChrome.css` + `user.js` em perfis Snap e nativos.
5. **Tema de Ícones HiDPI `GTA-VI-Vice` (`icons/GTA-VI-Vice/` & `scripts/build_gta_icons.py`)**:
   - Camada dedicada `@1x` e `@2x` (146 SVGs independentes, zero symlinks e sem `icon-theme.cache` defeituoso) herdando pastas neon `Sweet-Purple` e ícones `candy-icons`.
   - Ícones da Dock e sistema padronizados na paleta neon GTA VI: Firefox, Thunderbird, Arquivos (Nautilus), Centro de Aplicativos, Warp, Terminal (Ptyxis), Ajuda (Yelp), Recursos, Bitwarden, Configurações, qBittorrent, VSCode, Telegram e Lixeira (vazia e cheia), além de overrides `.desktop` em `~/.local/share/applications/`.
6. **GNOME Shell, GDM, Wallpapers 4K e Warp Terminal**:
   - Shell CSS (`themes/GTA-VI-Vice/gnome-shell/gnome-shell.css`), tela de login GDM (`gdm/gta-vi-gdm-theme.gresource`), wallpapers 4K (`wallpapers/`) e tema Warp (`warp/gta_vi_vice.yaml`).

## Estrutura de Diretórios
- `install.sh` / `rollback.sh`: instalação completa (com suporte a `--skip-gdm`) e reversão exata para o estado original.
- `scripts/build_gtk3_theme.py`: gera a base GTK3 autocontida.
- `scripts/build_gta_icons.py`: gera o tema de ícones `GTA-VI-Vice` (`@1x` e `@2x`).
- `scripts/build_gdm_theme.py`: compila o `gresource` da tela de login GDM.
- `scripts/generate_wallpapers.py`: gera os wallpapers 4K Vice City.
- `scripts/validate_theme.py`: suíte automatizada de validação (contraste WCAG, opacidade GTK3, sintaxe GTK4, Flatpak Qt6, Snap Firefox e resolução/renderização de ícones).
- `backup/`: backups automáticos de `dconf`, `gtk-3.0`, `gtk-4.0`, `kdeglobals`, perfis do Firefox, `.desktop` overrides e configurações do Warp.

## Como Usar
- **Aplicar tudo (incluindo GDM com `sudo`)**: `./install.sh`
- **Aplicar apenas no espaço do usuário (sem `sudo`)**: `./install.sh --skip-gdm`
- **Executar auditoria e validação automatizada**: `python3 scripts/validate_theme.py`
- **Reverter completamente o tema**: `./rollback.sh`
