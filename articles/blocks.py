"""
Reusable StreamField blocks for ArticlePage body content.

In Wagtail, StreamField lets editors compose an article out of structured,
reusable blocks (headings, text, images, quotes, embeds, galleries) instead
of one giant HTML textarea.
"""

from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock


class HeadingBlock(blocks.StructBlock):
    """A section heading or subheading inside an article."""

    heading_text = blocks.CharBlock(
        required=True,
        max_length=200,
        help_text="Heading displayed inside the article body.",
    )
    level = blocks.ChoiceBlock(
        choices=[
            ("h2", "H2 — Main Section Heading"),
            ("h3", "H3 — Subheading"),
        ],
        default="h2",
    )

    class Meta:
        icon = "title"
        label = "Heading"
        template = "articles/blocks/heading_block.html"


class ImageBlock(blocks.StructBlock):
    """An image from Wagtail's built-in image library with an optional caption."""

    image = ImageChooserBlock(required=True)
    caption = blocks.CharBlock(
        required=False,
        max_length=250,
        help_text="Optional caption or photo credit shown below the image.",
    )

    class Meta:
        icon = "image"
        label = "Image"
        template = "articles/blocks/image_block.html"


class QuoteBlock(blocks.StructBlock):
    """A highlighted pull-quote with an optional attribution."""

    quote_text = blocks.TextBlock(required=True)
    attribution = blocks.CharBlock(
        required=False,
        max_length=120,
        help_text="Person or source being quoted (optional).",
    )

    class Meta:
        icon = "openquote"
        label = "Quote"
        template = "articles/blocks/quote_block.html"


class GalleryBlock(blocks.StructBlock):
    """A simple multi-image photo gallery."""

    heading = blocks.CharBlock(
        required=False,
        max_length=120,
        help_text="Optional title displayed above the gallery.",
    )
    images = blocks.ListBlock(
        ImageChooserBlock(),
        min_num=2,
        max_num=8,
        help_text="Choose between 2 and 8 images for the gallery grid.",
    )

    class Meta:
        icon = "grip"
        label = "Image Gallery"
        template = "articles/blocks/gallery_block.html"
