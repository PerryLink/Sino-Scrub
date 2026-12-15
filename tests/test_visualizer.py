"""终端可视化测试"""

import io

from rich.console import Console
from rich.text import Text

from sino_scrub.visualizer import DiffVisualizer


def test_debug_fields_are_escaped():
    """关键词/替换词/原因/类别中的 Rich 标记不应破坏渲染。"""
    visualizer = DiffVisualizer()
    visualizer.console = Console(file=io.StringIO(), force_terminal=False)
    changes = [{
        'keyword': '[red]旧词',
        'replacement': '[green]新词',
        'reason': '原因 [/] 含标记',
        'category': '[bold]自定义',
        'start': 0,
        'end': 3,
        'replacement_start': 0,
        'replacement_end': 3,
    }]

    visualizer.show_diff('[red]旧词', '[green]新词', changes)

    output = visualizer.console.file.getvalue()
    assert 'Debug Information' in output
    assert '[red]旧词' in output


def test_diff_highlights_each_duplicate_at_its_own_span(monkeypatch):
    """重复关键词应使用每次变更的 start/end，而不是 .find() 的第一次位置。"""
    calls = []
    original_stylize = Text.stylize

    def spy(self, style, start, end):
        calls.append((style, start, end))
        return original_stylize(self, style, start, end)

    monkeypatch.setattr(Text, "stylize", spy)
    visualizer = DiffVisualizer()
    visualizer.console = Console(file=io.StringIO(), force_terminal=False)
    changes = [
        {
            'keyword': '送钟',
            'replacement': '送礼物',
            'reason': 'r',
            'category': 'cultural',
            'start': 0,
            'end': 2,
            'replacement_start': 0,
            'replacement_end': 3,
        },
        {
            'keyword': '送钟',
            'replacement': '送礼物',
            'reason': 'r',
            'category': 'cultural',
            'start': 3,
            'end': 5,
            'replacement_start': 4,
            'replacement_end': 7,
        },
    ]

    visualizer.show_diff('送钟和送钟', '送礼物和送礼物', changes)

    original_spans = [
        (start, end) for style, start, end in calls if style == "bold red on yellow"
    ]
    replacement_spans = [
        (start, end) for style, start, end in calls if style == "bold green on yellow"
    ]
    assert original_spans == [(0, 2), (3, 5)]
    assert replacement_spans == [(0, 3), (4, 7)]
