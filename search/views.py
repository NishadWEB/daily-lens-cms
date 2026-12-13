"""
Basic full-text article search using Wagtail's database search backend (PostgreSQL).
"""

from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.template.response import TemplateResponse

from articles.models import ArticlePage


def search(request):
    """Search published ArticlePage records by keyword."""
    search_query = request.GET.get("query", "").strip()
    page_number = request.GET.get("page", 1)

    if search_query:
        # Wagtail's .search() delegates to WAGTAILSEARCH_BACKENDS["default"]
        # which uses PostgreSQL full-text search.
        search_results = (
            ArticlePage.objects.live()
            .public()
            .select_related("cover_image", "author", "category")
            .search(search_query)
        )
    else:
        search_results = ArticlePage.objects.none()

    paginator = Paginator(search_results, 10)
    try:
        paginated_results = paginator.page(page_number)
    except PageNotAnInteger:
        paginated_results = paginator.page(1)
    except EmptyPage:
        paginated_results = paginator.page(paginator.num_pages)

    return TemplateResponse(
        request,
        "search/search.html",
        {
            "search_query": search_query,
            "search_results": paginated_results,
        },
    )
