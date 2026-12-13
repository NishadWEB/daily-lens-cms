"""
Models for The Daily Lens news hierarchy and editorial snippets.

Page hierarchy enforced by Wagtail:
HomePage -> SectionPage -> SubSectionPage -> ArticlePage
"""

from django.db import models

from wagtail import blocks
from wagtail.admin.panels import FieldPanel
from wagtail.embeds.blocks import EmbedBlock
from wagtail.fields import StreamField
from wagtail.models import Page
from wagtail.search import index
from wagtail.snippets.models import register_snippet

from .blocks import GalleryBlock, HeadingBlock, ImageBlock, QuoteBlock


@register_snippet
class Author(models.Model):
    """
    A journalist or contributor, managed in Wagtail Admin under Snippets.
    Snippets are reusable non-page data models (they do not have their own URL).
    """

    name = models.CharField(max_length=120)
    role = models.CharField(
        max_length=120,
        blank=True,
        help_text="Editorial role, e.g. Technology Reporter.",
    )
    bio = models.TextField(blank=True)
    photo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("role"),
        FieldPanel("bio"),
        FieldPanel("photo"),
    ]

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


@register_snippet
class Category(models.Model):
    """
    An article label (such as Deep Dive or Match Analysis), managed as a Snippet.
    """

    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=80, unique=True)
    description = models.TextField(blank=True)

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
        FieldPanel("description"),
    ]

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class SectionPage(Page):
    """
    Top-level news section under the Homepage (for example: Technology, Sports).
    Can only contain SubSectionPage children.
    """

    description = models.TextField(
        blank=True,
        help_text="Short summary displayed at the top of the section page.",
    )

    # Enforce hierarchy: HomePage -> SectionPage -> SubSectionPage
    parent_page_types = ["home.HomePage"]
    subpage_types = ["articles.SubSectionPage"]

    # Show newly created sections in the top navigation menu by default.
    show_in_menus_default = True

    content_panels = Page.content_panels + [
        FieldPanel("description"),
    ]

    def get_context(self, request):
        """
        Add this section's published subsections and articles to the template context.
        """
        context = super().get_context(request)

        # Direct child subsections of this section
        subsections = SubSectionPage.objects.live().child_of(self)

        # All published articles anywhere inside this section (across all subsections)
        articles = (
            ArticlePage.objects.live()
            .descendant_of(self)
            .select_related("cover_image", "author", "category")
            .order_by("-first_published_at")
        )

        context["subsections"] = subsections
        context["articles"] = articles
        return context


class SubSectionPage(Page):
    """
    A subsection under a SectionPage (for example: Artificial Intelligence, Cricket).
    Can only contain ArticlePage children.
    """

    description = models.TextField(
        blank=True,
        help_text="Short summary displayed at the top of the subsection page.",
    )

    # Enforce hierarchy: SectionPage -> SubSectionPage -> ArticlePage
    parent_page_types = ["articles.SectionPage"]
    subpage_types = ["articles.ArticlePage"]

    content_panels = Page.content_panels + [
        FieldPanel("description"),
    ]

    def get_context(self, request):
        """
        Add the parent section, sibling subsections, and published articles.
        """
        context = super().get_context(request)

        parent_section = self.get_parent().specific
        sibling_subsections = SubSectionPage.objects.live().child_of(parent_section)
        articles = (
            ArticlePage.objects.live()
            .child_of(self)
            .select_related("cover_image", "author", "category")
            .order_by("-first_published_at")
        )

        context["parent_section"] = parent_section
        context["sibling_subsections"] = sibling_subsections
        context["articles"] = articles
        return context


class ArticlePage(Page):
    """
    An individual news article living under a SubSectionPage.
    Supports Wagtail drafts, previews, revisions, moderation, and scheduled publishing.
    """

    introduction = models.TextField(
        help_text="Short summary displayed on article cards and below the headline.",
    )
    cover_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Main cover photo for this article.",
    )
    author = models.ForeignKey(
        Author,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="articles",
    )
    category = models.ForeignKey(
        Category,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="articles",
    )
    body = StreamField(
        [
            ("heading", HeadingBlock()),
            ("text", blocks.TextBlock(help_text="Plain text paragraph.")),
            (
                "rich_text",
                blocks.RichTextBlock(
                    features=["bold", "italic", "link", "ol", "ul", "hr"],
                    help_text="Formatted paragraph with bold, italic, links, and lists.",
                ),
            ),
            ("image", ImageBlock()),
            ("quote", QuoteBlock()),
            (
                "embed",
                EmbedBlock(
                    help_text="Paste a YouTube, Vimeo, or social media URL to embed."
                ),
            ),
            ("gallery", GalleryBlock()),
        ],
        blank=True,
        use_json_field=True,
    )

    # Articles live only under SubSectionPage and cannot have child pages.
    parent_page_types = ["articles.SubSectionPage"]
    subpage_types = []

    # Fields shown in the Wagtail Admin page editor
    content_panels = Page.content_panels + [
        FieldPanel("introduction"),
        FieldPanel("cover_image"),
        FieldPanel("author"),
        FieldPanel("category"),
        FieldPanel("body"),
    ]

    # Fields indexed by Wagtail's PostgreSQL database search backend
    search_fields = Page.search_fields + [
        index.SearchField("introduction"),
        index.SearchField("body"),
        index.RelatedFields("author", [index.SearchField("name")]),
        index.RelatedFields("category", [index.SearchField("name")]),
    ]

    def get_context(self, request):
        """
        Provide parent subsection, top-level section, and related articles
        for breadcrumbs and the 'More in this subsection' strip.
        """
        context = super().get_context(request)

        subsection = self.get_parent().specific
        section = subsection.get_parent().specific
        related_articles = (
            ArticlePage.objects.live()
            .child_of(subsection)
            .exclude(pk=self.pk)
            .select_related("cover_image", "author", "category")
            .order_by("-first_published_at")[:3]
        )

        context["subsection"] = subsection
        context["section"] = section
        context["related_articles"] = related_articles
        return context
