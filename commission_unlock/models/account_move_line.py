# Copyright 2026 Madooit
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import UserError


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    @api.model
    def action_unlock_settled(self):
        """Unset any_settled on commission invoice lines.

        Before unsetting, check if the line is part of any registered
        commission (has settlement_id). If so, raise a UserError warning
        the user to delete the line first.

        :return: True
        """
        self.ensure()
        for line in self:
            if line.any_settled:
                # Check if the line is part of a registered commission
                # A line is considered "in a commission" if it has a
                # settlement_id linked (i.e., it's part of a commission settlement)
                if line.settlement_id:
                    raise UserError(
                        self.env._(
                            "Cannot unset any_settled on commission line "
                            "%(line)s that is already registered in a "
                            "settlement. Please delete the line first "
                            "or cancel the associated settlement.",
                        )
                    )
            line.any_settled = False
        return True