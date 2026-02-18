import streamlit as st
import pymssql
import json
import os
import uuid
import base64
from datetime import datetime
from dotenv import load_dotenv
from rapidfuzz import fuzz
from azure.storage.blob import BlobServiceClient
import urllib.parse
from streamlit_scroll_to_top import scroll_to_here

load_dotenv()

# ============================================================
# CONFIGURAÇÃO DA PÁGINA
# ============================================================
st.set_page_config(
    page_title="Pole Finances 💰",
    page_icon="assets/images/favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# CONEXÃO COM BANCO DE DADOS
# ============================================================
SQL_SERVER = os.getenv("SQL_SERVER_NAME")
SQL_DATABASE = os.getenv("SQL_DATABASE_NAME")
SQL_USER = os.getenv("SQL_USERNAME")
SQL_PASS = os.getenv("SQL_PASSWORD")

BLOB_CONNECTION_STRING = os.getenv("BLOB_CONNECTION_STRING")
BLOB_CONTAINER_NAME = os.getenv("BLOB_CONTAINER_NAME")
BLOB_ACCOUNT_NAME = os.getenv("BLOB_ACCOUNT_NAME")

DEFAULT_IMAGE_URL = "https://cdn-icons-png.flaticon.com/512/2489/2489756.png"


def get_connection():
    return pymssql.connect(
        server=SQL_SERVER, user=SQL_USER,
        password=SQL_PASS, database=SQL_DATABASE,
    )


# ============================================================
# BLOB STORAGE — UPLOAD E DELETE
# ============================================================
def upload_blob(file) -> str:
    try:
        blob_service_client = BlobServiceClient.from_connection_string(BLOB_CONNECTION_STRING)
        container_client = blob_service_client.get_container_client(BLOB_CONTAINER_NAME)
        blob_name = str(uuid.uuid4()) + "_" + file.name
        blob_client = container_client.get_blob_client(blob_name)
        blob_client.upload_blob(file.read(), overwrite=True)
        return f"https://{BLOB_ACCOUNT_NAME}.blob.core.windows.net/{BLOB_CONTAINER_NAME}/{blob_name}"
    except Exception as e:
        st.error(f"Erro ao fazer upload da imagem: {e}")
        return ""


def delete_blob(image_url: str):
    """Remove imagem do Azure Blob Storage a partir da URL."""
    try:
        if not image_url or BLOB_ACCOUNT_NAME not in image_url:
            return  # Não é uma imagem do nosso Blob, só limpa do banco
        # Extrair o nome do blob da URL
        blob_name = image_url.split(f"{BLOB_CONTAINER_NAME}/")[-1]
        if blob_name:
            blob_service_client = BlobServiceClient.from_connection_string(BLOB_CONNECTION_STRING)
            container_client = blob_service_client.get_container_client(BLOB_CONTAINER_NAME)
            blob_client = container_client.get_blob_client(blob_name)
            blob_client.delete_blob()
    except Exception as e:
        # Não bloqueia a operação se falhar a remoção do blob
        st.warning(f"Aviso: não foi possível remover a imagem do storage: {e}")


# ============================================================
# CRUD
# ============================================================
def db_listar_recursos(idioma: str) -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor(as_dict=True)
    cursor.execute(
        "SELECT * FROM Recursos WHERE idioma = %s ORDER BY atualizado_em DESC",
        (idioma,),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    for row in rows:
        try:
            row["tags"] = json.loads(row["tags"]) if row["tags"] else []
        except (json.JSONDecodeError, TypeError):
            row["tags"] = []
    return rows


def db_inserir_recurso(titulo, descricao, url, tipo, autor, tags, idioma, imagem_url=None):
    conn = get_connection()
    cursor = conn.cursor()
    tags_json = json.dumps(tags, ensure_ascii=False)
    now = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")
    cursor.execute(
        """INSERT INTO Recursos
           (titulo, descricao, url, tipo, autor, tags, idioma, imagem_url, atualizado_em, criado_em)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (titulo, descricao, url, tipo, autor or None, tags_json, idioma,
         imagem_url or None, now, now),
    )
    conn.commit()
    cursor.close()
    conn.close()


def db_atualizar_recurso(resource_id, titulo, descricao, url, tipo, autor, tags, imagem_url=None, remover_imagem=False):
    conn = get_connection()
    cursor = conn.cursor()
    tags_json = json.dumps(tags, ensure_ascii=False)
    now = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")

    if remover_imagem:
        # Define imagem como NULL no banco
        cursor.execute(
            """UPDATE Recursos
               SET titulo=%s, descricao=%s, url=%s, tipo=%s,
                   autor=%s, tags=%s, imagem_url=NULL, atualizado_em=%s
               WHERE id=%s""",
            (titulo, descricao, url, tipo, autor or None, tags_json, now, resource_id),
        )
    elif imagem_url:
        cursor.execute(
            """UPDATE Recursos
               SET titulo=%s, descricao=%s, url=%s, tipo=%s,
                   autor=%s, tags=%s, imagem_url=%s, atualizado_em=%s
               WHERE id=%s""",
            (titulo, descricao, url, tipo, autor or None, tags_json,
             imagem_url, now, resource_id),
        )
    else:
        # Mantém a imagem atual (não altera o campo)
        cursor.execute(
            """UPDATE Recursos
               SET titulo=%s, descricao=%s, url=%s, tipo=%s,
                   autor=%s, tags=%s, atualizado_em=%s
               WHERE id=%s""",
            (titulo, descricao, url, tipo, autor or None, tags_json, now, resource_id),
        )
    conn.commit()
    cursor.close()
    conn.close()


def db_excluir_recurso(resource_id):
    """Exclui recurso e sua imagem do Blob (se houver)."""
    conn = get_connection()
    cursor = conn.cursor(as_dict=True)
    # Buscar a URL da imagem antes de excluir
    cursor.execute("SELECT imagem_url FROM Recursos WHERE id = %s", (resource_id,))
    row = cursor.fetchone()
    if row and row.get("imagem_url"):
        delete_blob(row["imagem_url"])
    cursor.execute("DELETE FROM Recursos WHERE id = %s", (resource_id,))
    conn.commit()
    cursor.close()
    conn.close()


def db_buscar_recurso_por_id(resource_id: int) -> dict | None:
    """Busca um recurso pelo ID."""
    try:
        conn = get_connection()
        cursor = conn.cursor(as_dict=True)
        cursor.execute("SELECT * FROM Recursos WHERE id = %s", (resource_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row:
            try:
                row["tags"] = json.loads(row["tags"]) if row["tags"] else []
            except (json.JSONDecodeError, TypeError):
                row["tags"] = []
        return row
    except Exception:
        return None

# ============================================================
# TRADUÇÕES
# ============================================================
TRANSLATIONS = {
    "pt-BR": {
        "hero_title": "💰 Domine Sua Jornada Financeira",
        "hero_subtitle": "Recursos selecionados para o sucesso financeiro pessoal.",
        "search_placeholder": "Pesquise por 'orçamento', 'cripto', 'aposentadoria'...",
        "add_resource": "➕ Adicionar Recurso",
        "edit_resource": "✏️ Editar",
        "modal_title": "Adicionar Novo Recurso",
        "modal_edit_title": "Editar Recurso",
        "save_button": "💾 Salvar",
        "update_button": "🔄 Atualizar",
        "delete_button": "🗑️ Excluir",
        "cancel_button": "Cancelar",
        "export_json": "📤 Exportar",
        "import_json": "📥 Importar",
        "view_resource": "🔗 Ver Recurso",
        "sort_title": "Título",
        "sort_newest": "Mais Recentes",
        "sort_oldest": "Mais Antigos",
        "results_found": lambda c: f"{c} {'resultado encontrado' if c == 1 else 'resultados encontrados'}.",
        "no_results": "😔 Nenhum resultado encontrado.",
        "initial_msg": "🔍 Comece sua busca! Digite uma palavra-chave acima.",
        "delete_confirm": "Tem certeza que deseja excluir este recurso?",
        "footer": "© 2026 Central de Finanças Pessoais. Conhecimento é Poder.",
        "lang_switch": "🇺🇸 EN-US",
        "title_label": "Título",
        "desc_label": "Descrição",
        "url_label": "URL do Recurso",
        "type_label": "Tipo (ex: Livro, Canal no YouTube)",
        "author_label": "Autor (opcional)",
        "tags_label": "Tags (separadas por vírgula)",
        "image_label": "Imagem do cartão (upload)",
        "image_url_label": "Ou cole a URL da imagem",
        "image_current": "📷 Imagem atual:",
        "image_remove": "🗑️ Remover imagem atual",
        "image_remove_help": "Marque para excluir a imagem deste cartão",
        "sort_label": "Ordenar por",
        "import_success": "✅ Importação concluída!",
        "import_error": "❌ Erro na importação.",
        "share_email": "📧 Compartilhar por E-mail",
        "share_whatsapp": "💬 Compartilhar no WhatsApp",
        "share_telegram": "✈️ Compartilhar no Telegram",
        "confirm_delete_title": "Confirmar Exclusão",
        "confirm_delete_msg": "Tem certeza que deseja excluir o recurso abaixo? Esta ação não pode ser desfeita.",
        "confirm_yes_delete": "Sim, excluir",
        "confirm_no_cancel": "Não, cancelar",
    },
    "en-US": {
        "hero_title": "💰 Master Your Money Journey",
        "hero_subtitle": "Curated resources for personal finance success.",
        "search_placeholder": "Search for 'budgeting', 'crypto', 'retirement'...",
        "add_resource": "➕ Add Resource",
        "edit_resource": "✏️ Edit",
        "modal_title": "Add New Resource",
        "modal_edit_title": "Edit Resource",
        "save_button": "💾 Save",
        "update_button": "🔄 Update",
        "delete_button": "🗑️ Delete",
        "cancel_button": "Cancel",
        "export_json": "📤 Export",
        "import_json": "📥 Import",
        "view_resource": "🔗 View Resource",
        "sort_title": "Title",
        "sort_newest": "Newest",
        "sort_oldest": "Oldest",
        "results_found": lambda c: f"{c} {'result' if c == 1 else 'results'} found.",
        "no_results": "😔 No results found.",
        "initial_msg": "🔍 Start your search! Type a keyword above.",
        "delete_confirm": "Are you sure you want to delete this resource?",
        "footer": "© 2026 Personal Finance Hub. Knowledge is Power.",
        "lang_switch": "🇧🇷 PT-BR",
        "title_label": "Title",
        "desc_label": "Description",
        "url_label": "Resource URL",
        "type_label": "Type (e.g., Book, YouTube Channel)",
        "author_label": "Author (optional)",
        "tags_label": "Tags (comma-separated)",
        "image_label": "Card image (upload)",
        "image_url_label": "Or paste image URL",
        "image_current": "📷 Current image:",
        "image_remove": "🗑️ Remove current image",
        "image_remove_help": "Check to delete this card's image",
        "sort_label": "Sort by",
        "import_success": "✅ Import completed!",
        "import_error": "❌ Import error.",
        "share_email": "📧 Share via Email",
        "share_whatsapp": "💬 Share on WhatsApp",
        "share_telegram": "✈️ Share on Telegram",
        "confirm_delete_title": "Confirm Deletion",
        "confirm_delete_msg": "Are you sure you want to delete the resource below? This action cannot be undone.",
        "confirm_yes_delete": "Yes, delete",
        "confirm_no_cancel": "No, cancel",
    },
}


# ============================================================
# BUSCA FUZZY
# ============================================================
def normalize_text(text: str) -> str:
    import unicodedata
    if not text:
        return ""
    nfkd = unicodedata.normalize("NFD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def search_resources(resources, query, threshold=60):
    if not query.strip():
        return resources
    query_norm = normalize_text(query)
    scored = []
    for res in resources:
        fields = [
            res.get("titulo", ""), res.get("descricao", ""),
            res.get("tipo", ""), " ".join(res.get("tags", [])),
        ]
        best = max(
            max(fuzz.partial_ratio(query_norm, normalize_text(f)),
                fuzz.token_set_ratio(query_norm, normalize_text(f)))
            for f in fields
        )
        if best >= threshold:
            scored.append((best, res))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [s[1] for s in scored]


# ============================================================
# SESSION STATE
# ============================================================
for key, default in [
    ("lang", "pt-BR"), ("editing_id", None),
    ("show_form", False), ("confirm_delete", None),
    ("scroll_to_top", False),  # NOVO
]:
    if key not in st.session_state:
        st.session_state[key] = default

t = TRANSLATIONS[st.session_state.lang]


# ============================================================
# CSS
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    .stApp { font-family: 'Inter', sans-serif; }
</style>
""", unsafe_allow_html=True)


# ============================================================
# HEADER / HERO
# ============================================================
col_h1, col_h2 = st.columns([6, 1])
with col_h2:
    if st.button(t["lang_switch"], key="lang_btn", use_container_width=True):
        st.session_state.lang = "en-US" if st.session_state.lang == "pt-BR" else "pt-BR"
        st.session_state.show_form = False
        st.session_state.editing_id = None
        st.session_state.confirm_delete = None
        st.rerun()

with open("assets/images/businessman-header.png", "rb") as f:
    img_b64 = base64.b64encode(f.read()).decode()

st.html(f"""
<div style="
    background:
        linear-gradient(rgba(0,0,0,0.55), rgba(0,0,0,0.55)),
        url('data:image/png;base64,{img_b64}')
        no-repeat center 30%;
    background-size: cover;
    color: white;
    padding: 3rem 2rem;
    border-radius: 0 0 20px 20px;
    text-align: center;
    margin: -1rem -1rem 1rem -1rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    font-family: 'Inter', sans-serif;
">
    <h1 style="font-size:2.5rem; font-weight:800; margin:0 0 0.3rem 0;
               color:white; text-shadow:2px 2px 4px rgba(0,0,0,0.3);">
        {t['hero_title']}
    </h1>
    <p style="font-size:1.15rem; opacity:0.95; color:white; margin:0;
              text-shadow:1px 1px 3px rgba(0,0,0,0.3);">
        {t['hero_subtitle']}
    </p>
</div>
""")


# ============================================================
# SCROLL AUTOMÁTICO PARA O TOPO
# ============================================================
if st.session_state.scroll_to_top:
    scroll_to_here()
    if st.session_state.show_form:
        st.toast("📝 Formulário aberto!", icon="✅")
    elif st.session_state.confirm_delete is not None:
        st.toast("⚠️ Confirme a exclusão abaixo.", icon="🗑️")
    st.session_state.scroll_to_top = False


# ============================================================
# BARRA DE BUSCA
# ============================================================
search_query = st.text_input(
    label="search",
    placeholder=t["search_placeholder"],
    label_visibility="collapsed",
    key="search_input",
)


# ============================================================
# BARRA DE AÇÕES
# ============================================================
col_sort, col_share, col_import, col_export, col_add = st.columns([2, 2, 1.5, 1.5, 2])

with col_sort:
    sort_options = {
        t["sort_newest"]: "newest",
        t["sort_oldest"]: "oldest",
        t["sort_title"]: "title",
    }
    sort_label = st.selectbox(
        t["sort_label"], options=list(sort_options.keys()),
        label_visibility="collapsed", key="sort_select",
    )
    sort_mode = sort_options[sort_label]

with col_share:
    app_url = "https://juniorpolegato.github.io/polefinancesaz/"
    msg_raw = f"Confira recursos de finanças: {app_url}"
    msg_encoded = urllib.parse.quote(msg_raw)
    subject_encoded = urllib.parse.quote("Pole Finances")

    with st.popover("📤 Compartilhar", use_container_width=True):
        st.link_button(
            t["share_email"],
            url=f"mailto:?subject={subject_encoded}&body={msg_encoded}",
            use_container_width=True,
        )
        st.link_button(
            t["share_whatsapp"],
            url=f"https://wa.me/?text={msg_encoded}",
            use_container_width=True,
        )
        st.link_button(
            t["share_telegram"],
            url=f"https://t.me/share/url?url={urllib.parse.quote(app_url)}&text={msg_encoded}",
            use_container_width=True,
        )

with col_import:
    with st.popover(t["import_json"], use_container_width=True):
        uploaded_file = st.file_uploader(
            t["import_json"], type=["json"],
            label_visibility="collapsed", key="import_file",
        )
    if uploaded_file is not None:
        try:
            imported_data = json.loads(uploaded_file.read().decode("utf-8"))
            if isinstance(imported_data, list):
                count = 0
                for item in imported_data:
                    titulo = item.get("title", item.get("titulo", ""))
                    descricao = item.get("description", item.get("descricao", ""))
                    url_val = item.get("url", "")
                    tipo = item.get("type", item.get("tipo", ""))
                    autor = item.get("author", item.get("autor", ""))
                    tags = item.get("tags", [])
                    img_url = item.get("imagem_url", item.get("image_url", ""))
                    if isinstance(tags, str):
                        tags = [tg.strip() for tg in tags.split(",")]
                    if titulo:
                        db_inserir_recurso(titulo, descricao, url_val, tipo, autor,
                                           tags, st.session_state.lang, img_url)
                        count += 1
                st.success(f"{t['import_success']} ({count})")
                st.rerun()
        except Exception:
            st.error(t["import_error"])

with col_export:
    export_data = db_listar_recursos(st.session_state.lang)
    export_list = [{
        "title": r["titulo"], "description": r["descricao"],
        "url": r["url"], "type": r["tipo"],
        "author": r.get("autor", ""), "tags": r["tags"],
        "image_url": r.get("imagem_url", ""),
        "lastUpdated": r["atualizado_em"].isoformat() if r["atualizado_em"] else "",
    } for r in export_data]
    st.download_button(
        label=t["export_json"],
        data=json.dumps(export_list, ensure_ascii=False, indent=2),
        file_name=f"polefinancesaz_{st.session_state.lang}.json",
        mime="application/json",
        use_container_width=True,
    )

with col_add:
    if st.button(t["add_resource"], use_container_width=True, type="primary"):
        st.session_state.show_form = True
        st.session_state.editing_id = None
        st.session_state.scroll_to_top = True  # NOVO

# ============================================================
# FORMULÁRIO ADICIONAR / EDITAR
# ============================================================
if st.session_state.show_form:
    is_edit = st.session_state.editing_id is not None
    form_title = t["modal_edit_title"] if is_edit else t["modal_title"]

    edit_data = {}
    if is_edit:
        for r in db_listar_recursos(st.session_state.lang):
            if r["id"] == st.session_state.editing_id:
                edit_data = r
                break

    has_current_image = is_edit and bool(edit_data.get("imagem_url"))

    with st.expander(f"📝 {form_title}", expanded=True):
        # Preview e opção de remover (FORA do form, pois checkbox dentro de form
        # não atualiza em tempo real)
        remove_image = False
        if has_current_image:
            st.markdown(f"**{t['image_current']}**")
            col_img_preview, col_img_action = st.columns([1, 2])
            with col_img_preview:
                st.image(edit_data["imagem_url"], width=200)
            with col_img_action:
                remove_image = st.checkbox(
                    t["image_remove"],
                    key="remove_image_checkbox",
                    help=t["image_remove_help"],
                )
                if remove_image:
                    st.warning("⚠️ A imagem será removida ao salvar.")
            st.divider()

        with st.form("resource_form", clear_on_submit=True):
            f_titulo = st.text_input(t["title_label"], value=edit_data.get("titulo", ""))
            f_descricao = st.text_area(t["desc_label"], value=edit_data.get("descricao", ""))
            f_url = st.text_input(t["url_label"], value=edit_data.get("url", ""))

            c1, c2 = st.columns(2)
            with c1:
                f_tipo = st.text_input(t["type_label"], value=edit_data.get("tipo", ""))
            with c2:
                f_autor = st.text_input(t["author_label"], value=edit_data.get("autor", "") or "")

            f_tags_str = st.text_input(
                t["tags_label"],
                value=", ".join(edit_data.get("tags", [])) if edit_data.get("tags") else "",
            )

            # Upload de nova imagem (ou substituição)
            if not remove_image:
                f_image_file = st.file_uploader(
                    t["image_label"], type=["jpg", "jpeg", "png", "webp"],
                    key="form_image_upload",
                )
                f_image_url = st.text_input(
                    t["image_url_label"],
                    value="" if has_current_image else "",
                )
            else:
                f_image_file = None
                f_image_url = ""

            cs, cc = st.columns(2)
            with cs:
                submitted = st.form_submit_button(
                    t["update_button"] if is_edit else t["save_button"],
                    type="primary", use_container_width=True,
                )
            with cc:
                cancelled = st.form_submit_button(t["cancel_button"], use_container_width=True)

            if submitted and f_titulo:
                tags_list = [tg.strip() for tg in f_tags_str.split(",") if tg.strip()]

                if is_edit:
                    if remove_image:
                        # Remover imagem do Blob e do banco
                        old_url = edit_data.get("imagem_url", "")
                        if old_url:
                            delete_blob(old_url)
                        db_atualizar_recurso(
                            st.session_state.editing_id, f_titulo, f_descricao,
                            f_url, f_tipo, f_autor, tags_list,
                            imagem_url=None, remover_imagem=True,
                        )
                    else:
                        # Resolver nova imagem
                        final_img = None
                        if f_image_file is not None:
                            # Se está substituindo, remove a antiga do Blob
                            old_url = edit_data.get("imagem_url", "")
                            if old_url:
                                delete_blob(old_url)
                            final_img = upload_blob(f_image_file)
                        elif f_image_url and f_image_url.strip():
                            # Se colou URL nova, remove a antiga do Blob
                            old_url = edit_data.get("imagem_url", "")
                            if old_url and BLOB_ACCOUNT_NAME in old_url:
                                delete_blob(old_url)
                            final_img = f_image_url.strip()

                        db_atualizar_recurso(
                            st.session_state.editing_id, f_titulo, f_descricao,
                            f_url, f_tipo, f_autor, tags_list, final_img,
                        )
                else:
                    # Novo recurso
                    final_img = None
                    if f_image_file is not None:
                        final_img = upload_blob(f_image_file)
                    elif f_image_url and f_image_url.strip():
                        final_img = f_image_url.strip()

                    db_inserir_recurso(
                        f_titulo, f_descricao, f_url, f_tipo, f_autor,
                        tags_list, st.session_state.lang, final_img,
                    )

                st.session_state.show_form = False
                st.session_state.editing_id = None
                st.rerun()

            if cancelled:
                st.session_state.show_form = False
                st.session_state.editing_id = None
                st.rerun()


# ============================================================
# CONFIRMAÇÃO DE EXCLUSÃO (com preview do card)
# ============================================================
if st.session_state.confirm_delete is not None:
    res_del = db_buscar_recurso_por_id(st.session_state.confirm_delete)
    if res_del:
        st.markdown("---")
        st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #4a1a1a, #2d1010);
                border: 2px solid #ff4444;
                border-radius: 16px;
                padding: 24px;
                margin-bottom: 16px;
            ">
                <h3 style="color: #ff6b6b; margin-top: 0; text-align: center;">
                    ⚠️ {t.get("confirm_delete_title", "Confirmar Exclusão")}
                </h3>
                <p style="color: #ffcccc; text-align: center; font-size: 1.1rem;">
                    {t.get("confirm_delete_msg", "Tem certeza que deseja excluir o recurso abaixo? Esta ação não pode ser desfeita.")}
                </p>
            </div>
        """, unsafe_allow_html=True)

        # Preview do card que será excluído
        with st.container(border=True):
            if res_del.get("imagem_url"):
                st.image(res_del["imagem_url"], use_container_width=True)
            st.markdown(f"### {res_del['titulo']}")
            if res_del.get("descricao"):
                st.markdown(f"_{res_del['descricao']}_")
            if res_del.get("url"):
                st.markdown(f"🔗 `{res_del['url']}`")
            if res_del.get("tipo"):
                st.markdown(f"📂 {res_del['tipo']}")
            if res_del.get("autor"):
                st.markdown(f"✍️ {res_del['autor']}")
            if res_del.get("tags"):
                tags_html = " ".join(f'`{tag}`' for tag in res_del["tags"])
                st.markdown(f"🏷️ {tags_html}")
            if res_del.get("criado_em"):
                data_formatada = res_del["criado_em"].strftime("%d/%m/%Y às %H:%M")
                st.markdown(f"📅 {data_formatada}")

        # Botões de confirmação
        col_yes, col_no = st.columns(2)
        with col_yes:
            if st.button(
                f"🗑️ {t.get('confirm_yes_delete', 'Sim, excluir')}",
                key="confirm_yes",
                use_container_width=True,
                type="primary"
            ):
                db_excluir_recurso(st.session_state.confirm_delete)
                st.session_state.confirm_delete = None
                st.rerun()
        with col_no:
            if st.button(
                f"↩️ {t.get('confirm_no_cancel', 'Não, cancelar')}",
                key="confirm_no",
                use_container_width=True
            ):
                st.session_state.confirm_delete = None
                st.rerun()

        st.markdown("---")


# ============================================================
# LISTAR RECURSOS
# ============================================================
resources = db_listar_recursos(st.session_state.lang)

if search_query:
    resources = search_resources(resources, search_query)

if sort_mode == "title":
    resources.sort(key=lambda r: (r.get("titulo") or "").lower())
elif sort_mode == "oldest":
    resources.sort(key=lambda r: r.get("atualizado_em") or datetime.min)

if search_query:
    if resources:
        st.markdown(f"**{t['results_found'](len(resources))}**")
    else:
        st.info(t["no_results"])

st.divider()

# ============================================================
# RENDERIZAR CARDS
# ============================================================
if resources:
    cols_per_row = 3
    for i in range(0, len(resources), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, col in enumerate(cols):
            idx = i + j
            if idx >= len(resources):
                break
            res = resources[idx]

            with col:
                with st.container(border=True):
                    # Imagem
                    img_url = res.get("imagem_url") or ""
                    if img_url and img_url.strip():
                        st.image(img_url, use_container_width=True)
                    else:
                        st.image(DEFAULT_IMAGE_URL, width=80)

                    # Título
                    st.subheader(res["titulo"])

                    # Autor
                    if res.get("autor"):
                        st.caption(f"*por {res['autor']}*")

                    # Descrição
                    st.write(res["descricao"])

                    # Tags
                    if res.get("tags"):
                        st.markdown(" ".join(f"`{tag}`" for tag in res["tags"]))

                    # Link
                    st.link_button(
                        f"{t['view_resource']} ({res['tipo']})",
                        url=res["url"],
                        use_container_width=True,
                    )

                    # Data
                    dt = res.get("atualizado_em")
                    if dt:
                        dt_str = dt.strftime("%d/%m/%Y %H:%M") if isinstance(dt, datetime) else str(dt)
                        st.caption(f"🕐 {dt_str}")

                    # Botões
                    b1, b2 = st.columns(2)
                    with b1:
                        if st.button(t["edit_resource"], key=f"edit_{res['id']}",
                                     use_container_width=True):
                            st.session_state.editing_id = res["id"]
                            st.session_state.show_form = True
                            st.session_state.scroll_to_top = True  # NOVO
                            st.rerun()
                    with b2:
                        if st.button(t["delete_button"], key=f"del_{res['id']}",
                                     use_container_width=True):
                            st.session_state.confirm_delete = res["id"]
                            st.session_state.scroll_to_top = True  # NOVO
                            st.rerun()
else:
    if not search_query:
        st.info(t["initial_msg"])

# ============================================================
# FOOTER
# ============================================================
st.divider()
st.caption(t["footer"])
