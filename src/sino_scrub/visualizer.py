"""终端可视化模块"""

from typing import List, Dict, Any, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.markup import escape


class DiffVisualizer:
    """差异可视化器

    使用 Rich 库显示文本清洗前后的对比
    """

    def __init__(self):
        self.console = Console()

    def show_diff(
        self,
        original: str,
        scrubbed: str,
        changes: Optional[List[Dict[str, Any]]] = None
    ) -> None:
        """显示文本清洗前后的对比

        Args:
            original: 原始文本
            scrubbed: 清洗后的文本
            changes: 变更列表（用于 Debug Mode）
        """
        # 创建对比表格
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("原文", style="red", width=50)
        table.add_column("清洗后", style="green", width=50)

        # 高亮显示变更
        if changes:
            original_text = Text(original)
            scrubbed_text = Text(scrubbed)

            # 标记原文中的敏感词
            for change in changes:
                keyword = change.get('keyword', '')
                start = change.get('start')
                end = change.get('end')
                if not isinstance(start, int) or not isinstance(end, int):
                    # Fallback for callers that did not supply spans.
                    start = original.find(keyword)
                    if start == -1:
                        continue
                    end = start + len(keyword)
                original_text.stylize(
                    "bold red on yellow", start, min(end, len(original))
                )

            # 标记替换后的词
            for change in changes:
                replacement = change.get('replacement', '')
                start = change.get('replacement_start')
                end = change.get('replacement_end')
                if not isinstance(start, int) or not isinstance(end, int):
                    # Fallback for callers that did not supply replacement spans.
                    start = scrubbed.find(replacement)
                    if start == -1:
                        continue
                    end = start + len(replacement)
                scrubbed_text.stylize(
                    "bold green on yellow", start, min(end, len(scrubbed))
                )

            table.add_row(original_text, scrubbed_text)
        else:
            # Rich parses markup in string cells; escape user-controlled text.
            table.add_row(escape(original), escape(scrubbed))

        self.console.print(table)

        # 显示 Debug 信息
        if changes:
            self.console.print("\n[bold cyan]Debug Information:[/bold cyan]")
            for i, change in enumerate(changes, 1):
                self.console.print(
                    f"\n  {i}. [red]'{escape(change.get('keyword', ''))}'[/red] → "
                    f"[green]'{escape(change.get('replacement', ''))}'[/green]"
                )
                if change.get('category'):
                    self.console.print(
                        "     Category: [yellow]"
                        + escape(f"[{change['category']}]")
                        + "[/yellow]"
                    )
                if change.get('reason'):
                    self.console.print(
                        f"     Reason: {escape(str(change['reason']))}"
                    )

    def show_simple(self, text: str) -> None:
        """简单显示清洗后的文本

        Args:
            text: 要显示的文本
        """
        self.console.print(text, markup=False)
