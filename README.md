# Acervo da Biblioteca: API REST em Django + App Flet

Trabalho final de Programação III.

**Autoria:** João Augusto Crestani dos Santos e Maria Eduarda Gonçalves Rodrigues

## Sobre o projeto

Sistema para gerenciar o acervo de uma biblioteca, dividido em duas partes:

- **API (Django):** guarda os livros num banco SQLite e responde sempre em JSON.
- **App (Flet):** interface que não guarda dados. Tudo o que mostra vem da API e tudo o que altera é enviado para ela, usando a biblioteca `requests`.