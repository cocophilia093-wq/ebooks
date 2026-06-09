"""ebooks 搜索工具，供 LLM 调用。"""

from __future__ import annotations

from typing import Annotated

from src.app.plugin_system.api.service_api import get_service
from src.core.components.base.tool import BaseTool
from src.core.components.types import ChatType
from src.kernel.logger import get_logger

from .service.ebooks_service import (
    ALL_PLATFORMS,
    PLATFORM_ANNAS,
    PLATFORM_ARCHIVE,
    PLATFORM_CALIBRE,
    PLATFORM_LIBER3,
    PLATFORM_ZLIB,
    EbooksService,
)

logger = get_logger("ebooks.tool")


class SearchEbooksTool(BaseTool):
    """多平台电子书搜索工具。"""

    tool_name: str = "search_ebooks"
    tool_description: str = (
        "搜索多个电子书平台（Calibre-Web、Liber3、Archive.org、Z-Library、Anna's Archive），"
        "返回书籍标题、作者、年份、下载信息等。当用户询问、查找或想要某本书时调用。"
    )
    chat_type: ChatType = ChatType.ALL
    dependencies: list[str] = ["ebooks:service:ebooks"]

    async def execute(
        self,
        query: Annotated[str, "搜索关键词，可以是书名、作者或主题"],
        platform: Annotated[
            str,
            "要搜索的平台。可选值：all（全部）、calibre（Calibre-Web）、liber3、archive（Archive.org）、zlib（Z-Library）、annas（Anna's Archive）。默认为 all。",
        ] = "all",
        limit: Annotated[int, "返回结果最大数量，1-50 之间，默认 10"] = 10,
    ) -> tuple[bool, str | dict]:
        """执行搜索。"""
        if not query or not query.strip():
            return False, "搜索关键词不能为空。"

        platform = (platform or "all").lower().strip()

        service: EbooksService | None = get_service("ebooks:service:ebooks")
        if service is None:
            return False, "ebooks 服务未启用。"

        try:
            if platform == "all":
                results = await service.search_all(query, limit)
                header = f"在所有平台搜索 \"{query}\"，共 {len(results)} 条结果："
            elif platform in ALL_PLATFORMS:
                results = await service.search_platform(platform, query, limit)
                header = f"在 {platform} 搜索 \"{query}\"，共 {len(results)} 条结果："
            else:
                return False, (
                    f"不支持的平台 \"{platform}\"。可选值：all、calibre、liber3、archive、zlib、annas。"
                )

            if not results:
                return True, f"未在 {platform} 搜索到与 \"{query}\" 相关的书籍。"

            text = service.format_search_results(results, header)
            return True, text
        except Exception as e:
            logger.error(f"搜索工具执行失败: {e}")
            return False, f"搜索时发生错误: {e}"


# 平台常量供下游引用
__all__ = [
    "SearchEbooksTool",
    "PLATFORM_ANNAS",
    "PLATFORM_ARCHIVE",
    "PLATFORM_CALIBRE",
    "PLATFORM_LIBER3",
    "PLATFORM_ZLIB",
]
