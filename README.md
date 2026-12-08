# Acervo da Biblioteca: API REST em Django + App Flet

Trabalho final de Programação III.

**Autoria:** João Augusto Crestani dos Santos e Maria Eduarda Gonçalves Rodrigues

## Sobre o projeto

Sistema para gerenciar o acervo de uma biblioteca, dividido em duas partes:

- **API (Django):** guarda os livros num banco SQLite e responde sempre em JSON.
- **App (Flet):** interface que não guarda dados. Tudo o que mostra vem da API e tudo o que altera é enviado para ela, usando a biblioteca `requests`.

## Estrutura de pastas

```
.
├── app/                     # App Flet
│   ├── main.py
│   └── requirements.txt
├── Biblioteca/              # Projeto Django (API)
│   ├── acervo/              # App Django do acervo
│   │   ├── models.py        # Model Livro
│   │   ├── views.py         # Rotas e validações
│   │   └── urls.py          # Rotas da API
│   ├── config/              # Configurações do Django
│   ├── db.sqlite3           # Banco com os livros cadastrados
│   ├── manage.py
│   └── requirements.txt
└── README.md
```

## Model Livro

| Campo            | Tipo no Django                          | Descrição                                  |
|------------------|-----------------------------------------|--------------------------------------------|
| `titulo`         | `CharField(max_length=200)`             | Título do livro                            |
| `autor`          | `CharField(max_length=100)`             | Autor                                      |
| `ano_publicacao` | `IntegerField`                          | Ano de publicação                          |
| `paginas`        | `IntegerField`                          | Número de páginas                          |
| `disponivel`     | `BooleanField(default=True)`            | Se o livro está disponível                 |
| `isbn`           | `CharField(max_length=13, unique=True)` | ISBN, único por livro                      |
| `genero`         | `CharField(max_length=50)`              | Gênero                                     |
| `editora`        | `CharField(max_length=100)`             | Editora                                    |

## Rotas da API

Recurso: `livros`. Todas as respostas são em JSON.

| Método | Rota                    | O que faz                                       | Sucesso |
|--------|-------------------------|-------------------------------------------------|---------|
| GET    | `/livros/`              | Lista todos os livros                           | 200     |
| GET    | `/livros/?busca=texto`  | Lista os livros cujo título contém o texto      | 200     |
| GET    | `/livros/?disponivel=1` | Lista só os livros disponíveis                  | 200     |
| GET    | `/livros/<id>/`         | Mostra um livro                                 | 200     |
| POST   | `/livros/`              | Cadastra um livro com os dados enviados em JSON | 201     |
| PUT    | `/livros/<id>/`         | Altera um livro com os dados enviados em JSON   | 200     |
| DELETE | `/livros/<id>/`         | Exclui um livro                                 | 204     |

A lista (`GET /livros/`) devolve os livros dentro da chave `livros`:

```json
{ "livros": [ { "id": 1, "titulo": "...", "autor": "..." } ] }
```

### Erros da API

Quando algo falha, a API responde com o código correspondente e uma mensagem:

```json
{ "erro": "mensagem explicando o problema" }
```

- **400:** dados inválidos (veja as validações abaixo).
- **404:** o livro com o `id` pedido não existe.

## Validações

Antes de salvar um livro (POST e PUT), a API confere:

- o corpo é um JSON válido e é um objeto;
- os campos obrigatórios estão preenchidos: título, autor, ano de publicação, páginas, ISBN, gênero e editora;
- `disponivel`, quando enviado, é `true` ou `false`;
- ano de publicação e páginas são números maiores que zero;
- o ISBN tem no máximo 13 caracteres;
- não existe outro livro com o mesmo ISBN.

## Como rodar o projeto

### Passo 1: Iniciar a API (Django)

Abra um terminal na raiz do projeto, entre na pasta da API, instale as dependências e inicie o servidor:

```bash
cd Biblioteca
pip install -r requirements.txt
python manage.py runserver
```

**Deixe este terminal aberto enquanto estiver utilizando o sistema.**

### Passo 2: Iniciar o App (Flet)

Abra um **novo terminal**, volte para a raiz do projeto, entre na pasta do App, instale as dependências e execute:

```bash
cd app
pip install -r requirements.txt
python main.py
```

**Pronto!** Com a API e o App em execução, o sistema estará funcionando.

## Funcionalidades do app

- **Listar:** mostra os livros vindos da API, com título, autor, editora, ano, gênero, páginas, ISBN, ID e disponibilidade.
- **Filtrar:** campo de pesquisa por título, que usa o filtro `?busca=` da API.
- **Cadastrar e editar:** formulário que envia POST (novo) ou PUT (edição) e atualiza a lista em seguida.
- **Excluir:** pede confirmação antes de enviar o DELETE.

### Tratamento de erros no app

- **Servidor desligado:** o app avisa que não conseguiu conectar, em vez de travar ou fechar. O mesmo vale para demora na resposta (timeout).
- **Erro 400:** mostra no formulário a mensagem que a API devolveu.
- **Erro 404:** avisa que o livro não existe mais e atualiza a lista.

## Decisões e dificuldades

**Modelagem do banco (Model Livro)**

Optamos por criar o model `Livro` com os campos essenciais para a identificação de um exemplar em uma biblioteca (`titulo`, `autor`, `editora`, `ano_publicacao`, `genero`, `paginas`, `isbn` e `disponivel`). O campo `isbn` foi definido como `unique=True` porque, na vida real, o ISBN é o identificador único de uma edição de livro, o que evita cadastros duplicados. Já o campo `disponivel` recebeu `default=True` pensando na usabilidade: na maioria das vezes em que um livro é cadastrado no acervo, ele está disponível para empréstimo, então o formulário já vem com essa opção marcada.

**Validação (API e App)**

Decidimos fazer uma validação dupla, cada uma com seu papel. A API (no arquivo `views.py`) é a "fonte da verdade": ela confere se o JSON é válido, se os campos obrigatórios vieram, se o ano e as páginas são números maiores que zero, se o ISBN não passa de 13 caracteres e se não há duplicidade. O app Flet também faz uma validação básica antes de enviar (checa se título e autor estão preenchidos e se ano e páginas são números), mas o objetivo principal dele é **tratar os erros de rede**. Implementamos blocos específicos para `ConnectionError` (caso a API esteja desligada) e `Timeout` (caso a API demore a responder), garantindo que o app mostre uma mensagem amigável em vez de travar. Os erros 400 retornados pela API também são exibidos no formulário, e o erro 404 atualiza a lista automaticamente.

**Principais dificuldades**

A maior dificuldade foi a **integração entre o Flet e o Django**. No início, a busca não filtrava os resultados (a API retornava o acervo inteiro). Percebemos que o parâmetro `?busca=` precisava ser tratado na view `lista_livros`; depois de ajustar essa lógica no backend, a pesquisa por título passou a funcionar corretamente. Outro ponto de atenção foi o formato do JSON: como a API devolve os dados com chaves que contêm espaços e acentos (por exemplo, `"ano de publicação"` e `"disponível"`), foi preciso garantir que o app Flet usasse exatamente essas chaves, senão os campos apareciam vazios na tela. Por fim, a migração para o Flet 1.0 exigiu adaptar o código, pois componentes como `ElevatedButton` e `ft.app` foram removidos (substituídos por `ft.Button` e `ft.run`).