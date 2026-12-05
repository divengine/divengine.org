from odoo import api, fields, models


class LibraryBook(models.Model):
    _name = "library.book"
    _description = "Book"

    name = fields.Char(required=True)
    isbn = fields.Char()
    author_id = fields.Many2one("res.partner", string="Author")
    pages = fields.Integer()
    is_long = fields.Boolean(compute="_compute_is_long")

    @api.depends("pages")
    def _compute_is_long(self):
        for book in self:
            book.is_long = book.pages > 500
