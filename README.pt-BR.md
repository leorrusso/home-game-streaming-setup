# Nota em português

Este repositório documenta como transformei um PC pequeno e simples (Linux, Ryzen com vídeo integrado, 8 GB de RAM em canal único) em um **videogame para a sala**: os emuladores rodam no PC, o **Sunshine** transmite a imagem e o **Moonlight** na TV LG (webOS) mostra tudo e devolve os comandos do controle Bluetooth.

O **Grok Bot** (meu assistente de IA) fez a maior parte da instalação, organiza a biblioteca, mede o desempenho antes de sugerir mudanças e segue regras de segurança: pede aprovação antes de mexer em serviços, firewall ou energia, nunca reinicia o gerenciador de tela remotamente e nunca mostra senhas ou PINs.

Os scripts em `scripts/` validam as pastas de jogos (detectam arquivos HTML falsos, vazios ou pequenos demais), geram playlists do RetroArch e tiram um retrato somente-leitura da saúde do PC.

**Aviso legal:** use apenas jogos e BIOS que você mesmo extraiu dos seus próprios cartuchos, discos e consoles. Este repositório não contém nem indica ROMs, ISOs ou BIOS. O resto está em inglês: comece pelo [README](README.md).
