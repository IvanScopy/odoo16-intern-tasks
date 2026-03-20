# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class poll(models.Model):
#     _name = 'poll.poll'
#     _description = 'poll.poll'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
from odoo import models, fields, api 

class PollQuestion(models.Model):
    _name = 'poll.question'
    _description = 'Câu hỏi khảo sát'

    name = fields.Char(string='Nội dung câu hỏi', required=True)
    is_active = fields.Boolean(string='Kích hoạt', default=True)

class PollAnswer(models.Model):
    _name = 'poll.answer'
    _description = 'Câu trả lời khảo sát'

    name = fields.Char(string='Nội dung câu trả lời', required=True)
    question_id = fields.Many2one('poll.question', string='Câu hỏi liên kết', ondelete='cascade')