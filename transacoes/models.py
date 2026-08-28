from django.db import models


class Transacao(models.Model):
    ENTRADA = 'entrada'
    SAIDA = 'saida'
    TIPO_CHOICES = [
        (ENTRADA, 'Entrada'),
        (SAIDA, 'Saída'),
    ]

    descricao = models.CharField('Descrição', max_length=200)
    valor = models.DecimalField('Valor', max_digits=12, decimal_places=2)
    tipo = models.CharField('Tipo', max_length=7, choices=TIPO_CHOICES)
    data = models.DateField('Data')
    criado_em = models.DateTimeField('Criado em', auto_now_add=True)

    class Meta:
        ordering = ['-data', '-criado_em']
        verbose_name = 'Transação'
        verbose_name_plural = 'Transações'

    def __str__(self):
        return f'{self.descricao} - R$ {self.valor}'

    @property
    def is_entrada(self):
        return self.tipo == self.ENTRADA
