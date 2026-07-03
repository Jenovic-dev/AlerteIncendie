import csv

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render

from apps.alertes.models import AlerteIncendie
from apps.casernes.models import Caserne


def _alertes_filtrees(request):
    alertes = AlerteIncendie.objects.select_related('intervention', 'intervention__caserne').all()

    date_debut = request.GET.get('date_debut')
    date_fin = request.GET.get('date_fin')
    caserne_id = request.GET.get('caserne')
    type_incendie = request.GET.get('type_incendie')
    gravite = request.GET.get('gravite')
    statut = request.GET.get('statut')

    if date_debut:
        alertes = alertes.filter(date_heure__date__gte=date_debut)
    if date_fin:
        alertes = alertes.filter(date_heure__date__lte=date_fin)
    if caserne_id:
        alertes = alertes.filter(intervention__caserne_id=caserne_id)
    if type_incendie:
        alertes = alertes.filter(type_incendie=type_incendie)
    if gravite:
        alertes = alertes.filter(gravite=gravite)
    if statut:
        alertes = alertes.filter(statut=statut)

    return alertes


@login_required
def index(request):
    alertes = _alertes_filtrees(request)
    context = {
        'alertes': alertes,
        'casernes': Caserne.objects.all(),
        'types': AlerteIncendie.TypeIncendie.choices,
        'gravites': AlerteIncendie.Gravite.choices,
        'statuts': AlerteIncendie.Statut.choices,
        'filters': request.GET,
    }
    return render(request, 'rapports/index.html', context)


@login_required
def export_csv(request):
    alertes = _alertes_filtrees(request)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="rapport_alertes.csv"'

    writer = csv.writer(response)
    writer.writerow(['ID', 'Type', 'Gravité', 'Adresse', 'Date/Heure', 'Statut', 'Caserne affectée', 'Score', 'Temps estimé (min)'])
    for alerte in alertes:
        intervention = getattr(alerte, 'intervention', None)
        writer.writerow([
            alerte.id,
            alerte.get_type_incendie_display(),
            alerte.get_gravite_display(),
            alerte.adresse,
            alerte.date_heure.strftime('%d/%m/%Y %H:%M'),
            alerte.get_statut_display(),
            intervention.caserne.nom if intervention else '-',
            intervention.score_decisionnel if intervention else '-',
            intervention.temps_estime_minutes if intervention else '-',
        ])
    return response


@login_required
def export_pdf(request):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
    from reportlab.lib.styles import getSampleStyleSheet

    alertes = _alertes_filtrees(request)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_alertes.pdf"'

    doc = SimpleDocTemplate(response, pagesize=landscape(A4))
    styles = getSampleStyleSheet()

    data = [['ID', 'Type', 'Gravité', 'Adresse', 'Date/Heure', 'Statut', 'Caserne', 'Score', 'Temps (min)']]
    for alerte in alertes:
        intervention = getattr(alerte, 'intervention', None)
        data.append([
            str(alerte.id),
            alerte.get_type_incendie_display(),
            alerte.get_gravite_display(),
            alerte.adresse,
            alerte.date_heure.strftime('%d/%m/%Y %H:%M'),
            alerte.get_statut_display(),
            intervention.caserne.nom if intervention else '-',
            str(intervention.score_decisionnel) if intervention else '-',
            str(intervention.temps_estime_minutes) if intervention else '-',
        ])

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#DC2626')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')]),
    ]))

    elements = [Paragraph("Rapport des alertes incendie", styles['Title']), table]
    doc.build(elements)
    return response
