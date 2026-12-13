"""
HomePage model for The Daily Lens.

Displays a featured story, the latest articles, and section-wise article groups.
"""

from django.db import models

from wagtail.admin.panels import FieldPanel
from wagtail.models import Page

from articles.models import ArticlePage, SectionPage, SubSectionPage


class HomePage(Page):
    """Root landing page for The Daily Lens."""

    intro = models.CharField(
        max_length=255,
        blank=True,
        default="Clear, thoughtful reporting across technology, sports, and the ideas shaping tomorrow.",
        help_text="Short editorial tagline shown near the top of the homepage.",
    )
    featured_article = models.ForeignKey(
        "articles.ArticlePage",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Optional hero article. Leave blank to automatically feature the newest article.",
    )

    parent_page_types = ["wagtailcore.Page"]
    subpage_types = ["articles.SectionPage"]
    max_count = 1

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("featured_article"),
    ]

    def get_context(self, request):
        """
        Query published articles and sections so the homepage can display:
        1. One featured hero article
        2. The latest articles
        3. Section-wise content grouped by published SectionPage
        """
        context = super().get_context(request)

        all_articles = (
            ArticlePage.objects.live()
            .public()
            .select_related("cover_image", "author", "category")
            .order_by("-first_published_at")
        )

        # Use the editor's chosen featured article if it is published;
        # otherwise fall back to the newest live article.
        featured = None
        if self.featured_article and self.featured_article.live:
            featured = self.featured_article
        elif all_articles.exists():
            featured = all_articles.first()

        if featured:
            latest_articles = all_articles.exclude(pk=featured.pk)[:6]
        else:
            latest_articles = all_articles[:6]

        # Build a straightforward list of sections with their subsections and articles
        sections = SectionPage.objects.live().child_of(self)
        section_blocks = []
        for section in sections:
            subsections = SubSectionPage.objects.live().child_of(section)
            section_articles = (
                ArticlePage.objects.live()
                .descendant_of(section)
                .select_related("cover_image", "author", "category")
                .order_by("-first_published_at")[:4]
            )
            section_blocks.append(
                {
                    "section": section,
                    "subsections": subsections,
                    "articles": section_articles,
                }
            )

        context["featured_article"] = featured
        context["latest_articles"] = latest_articles
        context["section_blocks"] = section_blocks
        return context
