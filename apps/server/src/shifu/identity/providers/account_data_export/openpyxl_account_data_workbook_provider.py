import json
from io import BytesIO
from typing import cast

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE, Cell
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

_MAX_CELL_LENGTH = 32_767
_MAX_SHEET_TITLE_LENGTH = 31
_MAX_COLUMN_WIDTH = 60

_SHEET_TITLES: dict[str, str] = {
    'goals': 'Objetivos',
    'skills': 'Habilidades',
    'competency_progress': 'Progresso nas competências',
    'activity_attempts': 'Tentativas',
    'activity_evaluations': 'Avaliações',
    'practice_drafts': 'Rascunhos de prática',
    'practice_photos': 'Fotos de prática',
    'gamification.profile': 'Gamificação',
    'xp_grants': 'XP recebido',
    'achievements': 'Conquistas',
    'practice_days': 'Dias praticados',
    'mentor_conversations': 'Conversas com o Mentor',
    'mentor_messages': 'Mensagens com o Mentor',
    'mentor_attachments': 'Anexos enviados ao Mentor',
    'learner_memories': 'Memórias do Mentor',
    'ai_usage_by_month': 'Uso de IA por mês',
    'streak_reminder': 'Lembrete de sequência',
    'push_devices': 'Aparelhos com notificação',
    'messages': 'E-mails enviados',
}

_COLUMN_TITLES: dict[str, str] = {
    'id': 'Identificador',
    'account_id': 'Identificador da conta',
    'display_name': 'Nome de exibição',
    'email': 'E-mail',
    'time_zone': 'Fuso horário',
    'appearance': 'Aparência',
    'status': 'Situação',
    'created_at': 'Criado em',
    'updated_at': 'Atualizado em',
    'confirmed_at': 'Confirmado em',
    'age_range': 'Faixa de idade',
    'privacy_policy_accepted_at': 'Política de privacidade aceita em',
    'privacy_policy_version': 'Versão da política aceita',
    'guardian_authorized_at': 'Autorização do responsável em',
    'guardian_consent_policy_version': 'Versão da política na autorização',
    'title': 'Título',
    'description': 'Descrição',
    'goal_id': 'Objetivo',
    'skill_id': 'Habilidade',
    'skill_experience_id': 'Habilidade no objetivo',
    'inclusion_reason': 'Motivo da inclusão',
    'started_at': 'Iniciado em',
    'completed_at': 'Concluído em',
    'completion_summary': 'Resumo da conclusão',
    'competency_id': 'Competência',
    'initial_progress': 'Progresso inicial',
    'current_progress': 'Progresso atual',
    'mastered_at': 'Dominada em',
    'activity_id': 'Atividade',
    'kind': 'Tipo',
    'answers': 'Respostas',
    'submitted_at': 'Enviada em',
    'attempt_id': 'Tentativa',
    'score': 'Nota',
    'parts': 'Partes avaliadas',
    'reflection': 'Reflexão',
    'owner_kind': 'Pertence a',
    'draft_id': 'Rascunho',
    'media_type': 'Tipo de arquivo',
    'size_bytes': 'Tamanho (bytes)',
    'state': 'Situação',
    'total_xp': 'XP total',
    'level': 'Nível',
    'streak_current': 'Sequência atual',
    'streak_longest': 'Maior sequência',
    'streak_latest_practice_date': 'Última prática',
    'reminder_hour': 'Hora do lembrete',
    'amount': 'Quantidade',
    'origin': 'Origem',
    'occurred_at': 'Ocorreu em',
    'granted_at': 'Concedido em',
    'achievement_id': 'Conquista',
    'achievement_name': 'Nome da conquista',
    'xp_reward': 'XP da conquista',
    'achieved_at': 'Conquistada em',
    'practice_date': 'Data da prática',
    'practiced_at': 'Praticou em',
    'last_activity_at': 'Última atividade',
    'session_id': 'Conversa',
    'role': 'Autor',
    'content': 'Conteúdo',
    'filename': 'Nome do arquivo',
    'category': 'Categoria',
    'month': 'Mês',
    'used_units': 'Unidades usadas',
    'limit_units': 'Limite de unidades',
    'enabled': 'Ativado',
    'type': 'Tipo',
    'channel': 'Canal',
    'sent_at': 'Enviado em',
}


class OpenpyxlAccountDataWorkbookProvider:
    """Write one sheet per kind of record, with Portuguese headers.

    Every value is written as data: text that looks like a formula stays text.
    """

    def render(self, document: dict[str, object]) -> bytes:
        workbook = Workbook()
        about = cast('Worksheet', workbook.active)
        about.title = 'Sobre'
        self._write_pairs(
            about,
            [
                ('Conteúdo', 'Cópia dos seus dados pessoais guardados pelo Shifu'),
                ('Gerado em', document.get('generated_at')),
                ('Versão do formato', document.get('format_version')),
            ],
        )
        account = self._mapping(document.get('account'))
        if account is not None:
            self._write_pairs(
                workbook.create_sheet('Conta'),
                [
                    (_COLUMN_TITLES.get(key, key), value)
                    for key, value in account.items()
                ],
            )
        used_titles = {'Sobre', 'Conta'}
        for section, content in document.items():
            if section in {'account', 'generated_at', 'format_version'}:
                continue
            records_by_name = self._mapping(content)
            if records_by_name is None:
                continue
            for name, records in records_by_name.items():
                title = self._unique_title(
                    _SHEET_TITLES.get(f'{section}.{name}')
                    or _SHEET_TITLES.get(name)
                    or name,
                    used_titles,
                )
                rows = self._rows(records)
                self._write_table(workbook.create_sheet(title), rows)
        output = BytesIO()
        workbook.save(output)
        return output.getvalue()

    @staticmethod
    def _mapping(value: object) -> dict[str, object] | None:
        if not isinstance(value, dict):
            return None
        entries = cast('dict[object, object]', value)
        return {str(key): item for key, item in entries.items()}

    @staticmethod
    def _rows(records: object) -> list[dict[str, object]]:
        if isinstance(records, list):
            items = cast('list[object]', records)
            mapped = [OpenpyxlAccountDataWorkbookProvider._mapping(i) for i in items]
            return [row for row in mapped if row is not None]
        row = OpenpyxlAccountDataWorkbookProvider._mapping(records)
        return [row] if row is not None else []

    def _write_table(self, sheet: Worksheet, rows: list[dict[str, object]]) -> None:
        columns: list[str] = []
        for row in rows:
            for key in row:
                if key not in columns:
                    columns.append(key)
        if not columns:
            self._set(sheet, 1, 1, 'Nenhum registro.')
            return
        for index, column in enumerate(columns, start=1):
            self._set(sheet, 1, index, _COLUMN_TITLES.get(column, column))
            sheet.cell(row=1, column=index).font = Font(bold=True)
        for row_index, row in enumerate(rows, start=2):
            for column_index, column in enumerate(columns, start=1):
                self._set(sheet, row_index, column_index, row.get(column))
        sheet.freeze_panes = 'A2'
        self._fit_columns(sheet)

    def _write_pairs(self, sheet: Worksheet, pairs: list[tuple[str, object]]) -> None:
        for row_index, (label, value) in enumerate(pairs, start=1):
            self._set(sheet, row_index, 1, label)
            sheet.cell(row=row_index, column=1).font = Font(bold=True)
            self._set(sheet, row_index, 2, value)
        self._fit_columns(sheet)

    @staticmethod
    def _set(sheet: Worksheet, row: int, column: int, value: object) -> None:
        cell = cast('Cell', sheet.cell(row=row, column=column))
        if value is None:
            return
        if isinstance(value, bool | int | float):
            cell.value = value
            return
        if isinstance(value, dict | list):
            text = json.dumps(value, ensure_ascii=False)
        else:
            text = str(value)
        cell.value = ILLEGAL_CHARACTERS_RE.sub('', text)[:_MAX_CELL_LENGTH]
        # Text from the holder or the Mentor must never run as a formula.
        cell.data_type = 's'

    @staticmethod
    def _fit_columns(sheet: Worksheet) -> None:
        for index, column in enumerate(sheet.iter_cols(values_only=True), start=1):
            width = max(
                (len(str(value)) for value in column if value is not None),
                default=10,
            )
            sheet.column_dimensions[get_column_letter(index)].width = min(
                width + 2, _MAX_COLUMN_WIDTH
            )

    @staticmethod
    def _unique_title(title: str, used: set[str]) -> str:
        base = title[:_MAX_SHEET_TITLE_LENGTH]
        candidate = base
        counter = 2
        while candidate in used:
            suffix = f' {counter}'
            candidate = base[: _MAX_SHEET_TITLE_LENGTH - len(suffix)] + suffix
            counter += 1
        used.add(candidate)
        return candidate
