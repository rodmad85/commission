# Copyright 2026 Madooit
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CommissionSection(models.Model):
    _inherit = "commission.section"

    amount_base_type = fields.Selection(
        selection=[
            ("gross_amount", "Sale/Invoice Amount"),
            ("net_amount", "Margin (Amount - Cost)"),
            ("net_amount_deduction", "Net (Gross - Taxes - Card Fee)"),
        ],
        string="Individual Base",
        help="If set, this base will be used instead of the commission's "
        "base for calculating this specific section.",
    )


class CommissionItem(models.Model):
    _inherit = "commission.item"

    amount_base_type = fields.Selection(
        selection=[
            ("gross_amount", "Sale/Invoice Amount"),
            ("net_amount", "Margin (Amount - Cost)"),
            ("net_amount_deduction", "Net (Gross - Taxes - Card Fee)"),
        ],
        string="Individual Base",
        help="If set, this base will be used instead of the commission's "
        "base for calculating this specific item.",
    )


class Commission(models.Model):
    _inherit = "commission"

    def _get_deducted_base_amount(self, base, product=None, quantity=0):
        """Calculate base amount for 'net_amount_deduction' type.

        This is a base implementation. The crm_commissions module provides
        a more complete implementation that handles:
        - Line taxes (deduct_taxes / tax_deduction_pct)
        - Card fee deduction (deduct_card_fee)

        Override this method in crm_commissions for full functionality.
        """
        self.ensure_one()
        # Base implementation: just return the base as-is
        # The actual deduction logic is in crm_commissions module
        return base

    def calculate_section(self, base, product=None, quantity=0):
        self.ensure_one()
        for section in self.section_ids:
            if section.amount_from <= base <= section.amount_to:
                # Use section's individual base if set, otherwise use commission's base
                amount_base_type = section.amount_base_type or self.amount_base_type
                section_base = base
                if amount_base_type == "net_amount" and product:
                    # If subtotal (sale_price * quantity) is less than
                    # standard_price * quantity, it means that we are selling at
                    # lower price than we bought, so set amount_base to 0
                    section_base = max([0, base - product.standard_price * quantity])
                elif amount_base_type == "net_amount_deduction":
                    # Delegate to helper method (overridden by crm_commissions)
                    section_base = self._get_deducted_base_amount(
                        base, product, quantity
                    )
                return section_base * section.percent / 100.0
        return 0.0


class CommissionLineMixin(models.AbstractModel):
    _inherit = "commission.line.mixin"

    def _get_commission_amount(self, commission, subtotal, product, quantity):
        """Get the commission amount for the data given. It's called by
        compute methods of children models.

        This means the inheritable method for modifying the amount of the commission.
        """
        self.ensure_one()
        if product.commission_free or not commission:
            return 0.0
        if commission.commission_type == "fixed":
            # For fixed commission, use the commission's base type
            if commission.amount_base_type == "net_amount":
                subtotal = max([0, subtotal - product.standard_price * quantity])
            elif commission.amount_base_type == "net_amount_deduction":
                # Delegate to helper method (overridden by crm_commissions)
                subtotal = commission._get_deducted_base_amount(
                    subtotal, product, quantity
                )
            return subtotal * (commission.fix_qty / 100.0)
        elif commission.commission_type == "section":
            # For section commission, pass product and quantity to calculate_section
            # so each section can use its own base type
            return commission.calculate_section(subtotal, product, quantity)
        elif commission.commission_type == "product":
            # For product criteria commission (commission.item), check individual base
            # The calling model should pass the commission_item in context or we need
            # to find it. For now we use the commission's base as default.
            # This will be overridden by the specific line models that know the item.
            if commission.amount_base_type == "net_amount":
                subtotal = max([0, subtotal - product.standard_price * quantity])
            elif commission.amount_base_type == "net_amount_deduction":
                subtotal = commission._get_deducted_base_amount(
                    subtotal, product, quantity
                )
            # Commission item logic is handled in the specific line compute methods
            return 0.0
        return 0.0


class SaleOrderLineAgent(models.Model):
    _inherit = "sale.order.line.agent"

    def _get_commission_amount(self, commission, subtotal, product, quantity):
        """Override to handle commission.item individual base."""
        self.ensure_one()
        if product.commission_free or not commission:
            return 0.0
        if commission.commission_type == "product" and self.applied_commission_item_id:
            # Use item's individual base if set, otherwise use commission's base
            item = self.applied_commission_item_id
            amount_base_type = item.amount_base_type or commission.amount_base_type
            if amount_base_type == "net_amount":
                subtotal = max([0, subtotal - product.standard_price * quantity])
            elif amount_base_type == "net_amount_deduction":
                # Delegate to helper method (overridden by crm_commissions)
                subtotal = commission._get_deducted_base_amount(
                    subtotal, product, quantity
                )
            if item.commission_type == "fixed":
                return subtotal * (item.fixed_amount / 100.0)
            elif item.commission_type == "percentage":
                return subtotal * (item.percent_amount / 100.0)
        return super()._get_commission_amount(commission, subtotal, product, quantity)


class AccountInvoiceLineAgent(models.Model):
    _inherit = "account.invoice.line.agent"

    def _get_commission_amount(self, commission, subtotal, product, quantity):
        """Override to handle commission.item individual base."""
        self.ensure_one()
        if product.commission_free or not commission:
            return 0.0
        if commission.commission_type == "product" and self.applied_commission_item_id:
            # Use item's individual base if set, otherwise use commission's base
            item = self.applied_commission_item_id
            amount_base_type = item.amount_base_type or commission.amount_base_type
            if amount_base_type == "net_amount":
                subtotal = max([0, subtotal - product.standard_price * quantity])
            elif amount_base_type == "net_amount_deduction":
                # Delegate to helper method (overridden by crm_commissions)
                subtotal = commission._get_deducted_base_amount(
                    subtotal, product, quantity
                )
            if item.commission_type == "fixed":
                return subtotal * (item.fixed_amount / 100.0)
            elif item.commission_type == "percentage":
                return subtotal * (item.percent_amount / 100.0)
        return super()._get_commission_amount(commission, subtotal, product, quantity)
