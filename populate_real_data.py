import os
import django
import random
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kinerja_office.settings')
django.setup()

from faker import Faker
from employees.models import Department, Employee
from django.contrib.auth.models import User

fake = Faker('id_ID')

# Real employee data
EMPLOYEE_DATA = [
    {
        'name': 'MAYA MARINA KAINDE, SH, MAP',
        'nip': '197109041998032006',
        'position': 'KEPALA DINAS',
        'rank': 'Pembina Utama Muda IV/c'
    },
    {
        'name': 'RICKY H.R. LALOAN, SH',
        'nip': '196907262003121004',
        'position': 'SEKRETARIS DINAS',
        'rank': 'Pembina Tk. I, IV/a'
    },
    {
        'name': 'DRS. VANDI V. MASWONGGO, M.Si',
        'nip': '197208301993111002',
        'position': 'Kabid Persandian dan Statistik',
        'rank': 'Pembina, IV/a'
    },
    {
        'name': 'DRS. ROLAND KAUNANG',
        'nip': '196712311993031071',
        'position': 'Kabid Layanan e-Government',
        'rank': 'Pembina, IV/a'
    },
    {
        'name': 'SEPDY A. TUMENGKOL, ST',
        'nip': '197109152006041008',
        'position': 'Kabid TIK',
        'rank': 'Pembina, IV/a'
    },
    {
        'name': 'HENGKY R.F. TANIOWAS, SE',
        'nip': '196908252002121002',
        'position': 'Kabid IKP',
        'rank': 'Penata Tk.I, III/d'
    },
    {
        'name': 'DJONI SANGGOR, SE',
        'nip': '196909231989121002',
        'position': 'Sandiman Muda',
        'rank': 'Penata Tk.I, III/d'
    },
    {
        'name': 'JEHESKIEL D. SINGKOH, SE',
        'nip': '197012261992030006',
        'position': 'Analisis Kebijakan Muda',
        'rank': 'Penata Tk.I, III/d'
    },
    {
        'name': 'JANSJE DIANE PESIK, S.Sos',
        'nip': '197301272007012010',
        'position': 'Analisis Kebijakan Muda',
        'rank': 'Penata Tk.I, III/d'
    },
    {
        'name': 'IMELDA LANGKAY',
        'nip': '196806301991032005',
        'position': 'Analisis Kebijakan Muda',
        'rank': 'Penata Tk.I, III/d'
    },
    {
        'name': 'DJOIS LEMBONG, SP',
        'nip': '197106052006042008',
        'position': 'Perencana Muda',
        'rank': 'Penata Tk.I, III/d'
    },
    {
        'name': 'JOICE MUNTU, S.Sos',
        'nip': '196908092007012022',
        'position': 'Analisis Kebijakan Muda',
        'rank': 'Penata Tk.I, III/d'
    },
    {
        'name': 'BRYAN JACK KOAMPA, SE',
        'nip': '198705162010011002',
        'position': 'Kasubag Keuangan',
        'rank': 'Penata Tk.I, III/d'
    },
    {
        'name': 'RISLIYANDO F. LUMOWA, S.STP',
        'nip': '199202202014061002',
        'position': 'Pranata Humas Muda',
        'rank': 'Penata Tk.I, III/d'
    },
    {
        'name': 'HENDRI A. RANTUNG, S.Kom',
        'nip': '199604242012011011',
        'position': 'Kasubag Umum dan Kepegawaian',
        'rank': 'Penata Muda Tk. I, III/b'
    },
    {
        'name': 'AGUSTIEN P. A. ROLOS',
        'nip': '196908181990022002',
        'position': 'Pelaksana',
        'rank': 'Pengatur Tk. I II/d'
    }
]

def populate_real_data():
    print('Updating employees with rank information...')

    # Update existing employees with rank information
    for data in EMPLOYEE_DATA:
        try:
            employee = Employee.objects.get(nip=data['nip'])
            employee.rank = data['rank']
            employee.save()
            print(f'✅ Updated employee rank: {data["name"]} - {data["rank"]}')
        except Employee.DoesNotExist:
            print(f'ℹ️ Employee not found: {data["name"]} ({data["nip"]})')

    print(f'Updated {Employee.objects.count()} employees')

if __name__ == '__main__':
    populate_real_data()
