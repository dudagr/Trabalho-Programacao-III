import flet as ft
import requests

URL = "http://127.0.0.1:8000/livros/"

def main(page: ft.Page):
    page.title = "Acervo - Livros"
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    campo_busca = ft.TextField(
        label = "Pesquisar no acervo (Título)",
        expand=True,
    )

    def buscar (e):
        termo = campo_busca.value.strip()

        if not termo:
            resultado_area.controls.clear()
            resultado_area.controls.append(
                ft.Text("Digite o título ou uma parte do título para pesquisar.", italic=True, color="grey")
            )
            page.update()
            return
        
        resultado_area.controls.clear()
        resultado_area.controls.append(ft.ProgressRing())
        page.update()

        try:
            resp = requests.get(URL, params={"busca": termo}, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.ConnectionError:
            resultado_area.controls.clear()
            resultado_area.controls.append(
                ft.Text("Não foi possível conectar ao servidor. Verifique se a API está ligada.", color="red")
            )
            page.update()
            return
        except requests.exceptions.Timeout:
            resultado_area.controls.clear()
            resultado_area.controls.append(
                ft.Text("O servidor demorou demais para responder.", color="red")
            )
            page.update()
            return
        except Exception as ex:
            resultado_area.controls.clear()
            resultado_area.controls.append(
                ft.Text(f"Erro ao consultar a API: {ex}", color="red")
            )
            page.update()
            return
        
        livros = data.get("livros", []) if isinstance(data, dict) else data

        resultado_area.controls.clear()

        if not livros:
            resultado_area.controls.append(
                ft.Text("Nenhum livro encontrado.", italic=True)
            )
        else:
            for livro in livros:
                resultado_area.controls.append(criar_card(livro))

        page.update()


    def abrir_formulario(livro=None):
        editando = livro is not None
        livro = livro or {}

        campo_titulo = ft.TextField(label="Título", value=livro.get("titulo", ""), dense=True)
        campo_autor = ft.TextField(label="Autor", value=livro.get("autor", ""), dense=True)
        campo_editora = ft.TextField(label="Editora", value=livro.get("editora", ""), dense=True)
        campo_genero = ft.TextField(label="Gênero", value=livro.get("gênero", ""), dense=True)
        campo_ano = ft.TextField(
            label="Ano de publicação",
            value=str(livro.get("ano de publicação", "") or ""),
            keyboard_type=ft.KeyboardType.NUMBER,
            dense=True,
        )
        campo_paginas = ft.TextField(
            label="Páginas",
            value=str(livro.get("paginas", "") or ""),
            keyboard_type=ft.KeyboardType.NUMBER,
            dense=True,
        )
        campo_isbn = ft.TextField(label="ISBN", value=livro.get("isbn", ""), dense=True)
        campo_disponivel = ft.Checkbox(
            label="Disponível",
            value=bool(livro.get("disponível", True)),
        )
        erro_text = ft.Text("", color="red", size=12)

        def salvar(e):
            titulo = campo_titulo.value.strip()
            autor = campo_autor.value.strip()

            if not titulo or not autor:
                erro_text.value = "Título e autor são obrigatórios."
                page.update()
                return

            try:
                ano = int(campo_ano.value) if campo_ano.value.strip() else None
                paginas = int(campo_paginas.value) if campo_paginas.value.strip() else None
            except ValueError:
                erro_text.value = "Ano e páginas devem ser números inteiros."
                page.update()
                return

            dados = {
                "titulo": titulo,
                "autor": autor,
                "editora": campo_editora.value.strip(),
                "ano_publicacao": ano,
                "genero": campo_genero.value.strip(),
                "paginas": paginas,
                "isbn": campo_isbn.value.strip(),
                "disponivel": campo_disponivel.value,
            }

            try:
                if editando:
                    resp = requests.put(f"{URL}{livro.get('id')}/", json=dados, timeout=10)
                else:
                    resp = requests.post(URL, json=dados, timeout=10)
                if resp.status_code == 400:
                    erro_text.value = resp.json().get("erro", "Dados inválidos.")
                    page.update()
                    return
                if resp.status_code == 404:
                    erro_text.value = "Este livro não existe mais. A lista foi atualizada."
                    page.update()
                    buscar(None)
                    return
                if not resp.ok:
                    erro_text.value = f"Erro {resp.status_code}"
                    page.update()
                    return
            except requests.exceptions.ConnectionError:
                erro_text.value = "Não foi possível conectar ao servidor. Verifique se a API está ligada."
                page.update()
                return
            except requests.exceptions.Timeout:
                erro_text.value = "O servidor demorou demais para responder."
                page.update()
                return
            except Exception as ex:
                erro_text.value = f"Erro ao salvar: {ex}"
                page.update()
                return

            page.pop_dialog()

            if not campo_busca.value.strip():
                campo_busca.value = titulo
            buscar(None)

        modal_formulario = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar livro" if editando else "Cadastrar livro"),
            content=ft.Column(
                controls=[
                    campo_titulo,
                    campo_autor,
                    campo_editora,
                    campo_ano,
                    campo_genero,
                    campo_paginas,
                    campo_isbn,
                    campo_disponivel,
                    erro_text,
                ],
                spacing=8,
                tight=True,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.pop_dialog()),
                ft.Button("Salvar", on_click=salvar),
            ],
        )
        page.show_dialog(modal_formulario)


    def cadastrar(e=None):
        abrir_formulario()


    def editar(livro):
        abrir_formulario(livro)

    def excluir(livro):
        erro_text = ft.Text("", color="red", size=12)
 
        def confirmar(e):
            try:
                resp = requests.delete(f"{URL}{livro.get('id')}/", timeout=10)
                if resp.status_code == 404:
                    erro_text.value = "Este livro não existe mais. A lista foi atualizada."
                    page.update()
                    buscar(None)
                    return
                resp.raise_for_status()
                page.pop_dialog()
                buscar(None)
            except requests.exceptions.ConnectionError:
                erro_text.value = "Não foi possível conectar ao servidor. Verifique se a API está ligada."
                page.update()
            except requests.exceptions.Timeout:
                erro_text.value = "O servidor demorou demais para responder."
                page.update()
            except Exception as ex:
                erro_text.value = f"Erro ao excluir: {ex}"
                page.update()
 
        modal_exclusao = ft.AlertDialog(
            modal=True,
            title=ft.Text("Excluir livro"),
            content=ft.Column(
                controls=[
                    ft.Text(
                        f"Tem certeza que deseja excluir "
                        f"\"{livro.get('titulo', 'Sem título')}\"?"
                    ),
                    erro_text,
                ],
                tight=True,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.pop_dialog()),
                ft.Button(
                    "Excluir",
                    on_click=confirmar,
                    bgcolor=ft.Colors.RED_400,
                    color=ft.Colors.WHITE,
                ),
            ],
        )
        page.show_dialog(modal_exclusao)


    resultado_area = ft.Column(spacing=8)

    def criar_card(livro: dict) -> ft.Card:
        disponivel = livro.get("disponível", False)
        cor_disp = "green" if disponivel else "red"
        texto_disp = "Disponível" if disponivel else "Indisponível"

        return ft.Card(
            content=ft.Container(
                padding=12,
                content=ft.Column(
                    [
                        ft.Text(
                            livro.get("titulo", "Sem título"),
                            weight=ft.FontWeight.BOLD,
                            size=16,
                        ),
                        ft.Text(f"Autor: {livro.get('autor', '-')}", size=13),
                        ft.Row(
                            [
                                ft.Text(f"Editora: {livro.get('editora', '-')}", size=12),
                                ft.Text(f"Ano: {livro.get('ano de publicação', '-')}", size=12),
                                ft.Text(f"Gênero: {livro.get('gênero', '-')}", size=12),
                                ft.Text(f"Páginas: {livro.get('paginas', '-')}", size=12),
                            ],
                            wrap=True,
                            spacing=16,
                        ),
                        ft.Row(
                            [
                                ft.Text(f"ISBN: {livro.get('isbn', '-')}", size=12),
                                ft.Text(f"ID: {livro.get('id', '-')}", size=12),
                                ft.Text(
                                    texto_disp,
                                    size=12,
                                    color=cor_disp,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ],
                            spacing=16,
                        ),
                        ft.Row(
                            [
                                ft.Button(
                                    "Editar",
                                    on_click=lambda e, l=livro: editar(l),
                                ),
                                ft.Button(
                                    "Excluir",
                                    on_click=lambda e, l=livro: excluir(l),
                                    bgcolor=ft.Colors.RED_400,
                                    color=ft.Colors.WHITE,
                                ),
                            ],
                            spacing=8,
                        )
                    ],
                    spacing=4,
                ),
            )
        )
    
    botao_cadastrar = ft.Button("Cadastrar Livro" ,on_click=cadastrar)
    campo_busca.on_submit = buscar
    botao_buscar = ft.Button("Pesquisar", on_click=buscar)

    page.add(
        ft.Row([campo_busca, botao_buscar, botao_cadastrar]),
        ft.Divider(),
        resultado_area,
    )


if __name__ == "__main__":
    ft.run(main)