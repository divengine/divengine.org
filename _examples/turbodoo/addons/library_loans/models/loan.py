from odoo import fields, models


class LibraryLoan(models.Model):
    _name = "library.loan"
    _description = "Loan"

    book_id = fields.Many2one("library.book", required=True)
    partner_id = fields.Many2one("res.partner", string="Borrower")
    due = fields.Date()


class LibraryBook(models.Model):
    _inherit = "library.book"

    loan_ids = fields.One2many("library.loan", "book_id")
    on_loan = fields.Boolean()
