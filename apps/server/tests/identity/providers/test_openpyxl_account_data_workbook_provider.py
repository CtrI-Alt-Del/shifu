from io import BytesIO

from openpyxl import load_workbook
from openpyxl.workbook.workbook import Workbook

from shifu.identity.providers.account_data_export import (
    OpenpyxlAccountDataWorkbookProvider,
)


def _open(document: dict[str, object]) -> Workbook:
    content = OpenpyxlAccountDataWorkbookProvider().render(document)
    return load_workbook(BytesIO(content))


class TestOpenpyxlAccountDataWorkbookProvider:
    def test_should_write_one_sheet_per_record_kind_with_portuguese_headers(
        self,
    ) -> None:
        workbook = _open(
            {
                'format_version': 1,
                'generated_at': '2026-11-24T12:00:00+00:00',
                'account': {'email': 'maria@example.com', 'display_name': 'Maria'},
                'learning': {
                    'goals': [{'title': 'Python', 'created_at': '2026-11-01'}],
                    'practice_photos': [],
                },
                'gamification': {'profile': {'total_xp': 120, 'level': 2}},
            }
        )

        assert workbook.sheetnames == [
            'Sobre',
            'Conta',
            'Objetivos',
            'Fotos de prática',
            'Gamificação',
        ]
        assert workbook['Conta']['A1'].value == 'E-mail'
        assert workbook['Conta']['B1'].value == 'maria@example.com'
        goals = workbook['Objetivos']
        assert [cell.value for cell in goals[1]] == ['Título', 'Criado em']
        assert [cell.value for cell in goals[2]] == ['Python', '2026-11-01']
        assert workbook['Fotos de prática']['A1'].value == 'Nenhum registro.'
        assert workbook['Gamificação']['A2'].value == 120

    def test_should_keep_formula_like_text_and_nested_values_as_text(self) -> None:
        workbook = _open(
            {
                'account': {},
                'intelligence': {
                    'mentor_messages': [
                        {
                            'content': '=HYPERLINK("http://evil.test")',
                            'role': 'learner\x07',
                        }
                    ],
                },
                'learning': {
                    'activity_attempts': [{'answers': {'choice': ['a', 'b']}}]
                },
            }
        )

        message = workbook['Mensagens com o Mentor']['A2']
        assert message.data_type == 's'
        assert message.value == '=HYPERLINK("http://evil.test")'
        assert workbook['Mensagens com o Mentor']['B2'].value == 'learner'
        assert workbook['Tentativas']['A2'].value == '{"choice": ["a", "b"]}'
