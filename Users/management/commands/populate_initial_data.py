"""
Management command to populate initial regions and universities in Tanzania
Run: python manage.py populate_initial_data
"""
from django.core.management.base import BaseCommand
from Users.models import Region, University


class Command(BaseCommand):
    help = 'Populates initial regions and universities in Tanzania'

    def handle(self, *args, **options):
        # Tanzania Regions
        regions_data = [
            {'name': 'Arusha', 'code': 'AR'},
            {'name': 'Dar es Salaam', 'code': 'DS'},
            {'name': 'Dodoma', 'code': 'DO'},
            {'name': 'Geita', 'code': 'GE'},
            {'name': 'Iringa', 'code': 'IR'},
            {'name': 'Kagera', 'code': 'KA'},
            {'name': 'Katavi', 'code': 'KT'},
            {'name': 'Kigoma', 'code': 'KI'},
            {'name': 'Kilimanjaro', 'code': 'KL'},
            {'name': 'Lindi', 'code': 'LI'},
            {'name': 'Manyara', 'code': 'MY'},
            {'name': 'Mara', 'code': 'MR'},
            {'name': 'Mbeya', 'code': 'MB'},
            {'name': 'Morogoro', 'code': 'MO'},
            {'name': 'Mtwara', 'code': 'MT'},
            {'name': 'Mwanza', 'code': 'MW'},
            {'name': 'Njombe', 'code': 'NJ'},
            {'name': 'Pemba North', 'code': 'PN'},
            {'name': 'Pemba South', 'code': 'PS'},
            {'name': 'Pwani', 'code': 'PW'},
            {'name': 'Rukwa', 'code': 'RK'},
            {'name': 'Ruvuma', 'code': 'RV'},
            {'name': 'Shinyanga', 'code': 'SH'},
            {'name': 'Simiyu', 'code': 'SI'},
            {'name': 'Singida', 'code': 'SG'},
            {'name': 'Songwe', 'code': 'SW'},
            {'name': 'Tabora', 'code': 'TA'},
            {'name': 'Tanga', 'code': 'TN'},
            {'name': 'Unguja North', 'code': 'UN'},
            {'name': 'Unguja South', 'code': 'US'},
        ]

        self.stdout.write('Creating regions...')
        regions = {}
        for region_data in regions_data:
            region, created = Region.objects.get_or_create(
                name=region_data['name'],
                defaults={'code': region_data['code']}
            )
            regions[region.name] = region
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created region: {region.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Region already exists: {region.name}'))

        # Tanzania Universities
        universities_data = [
            {'name': 'University of Dar es Salaam', 'region': 'Dar es Salaam'},
            {'name': 'Sokoine University of Agriculture', 'region': 'Morogoro'},
            {'name': 'Nelson Mandela African Institution of Science and Technology', 'region': 'Arusha'},
            {'name': 'Muhimbili University of Health and Allied Sciences', 'region': 'Dar es Salaam'},
            {'name': 'Ardhi University', 'region': 'Dar es Salaam'},
            {'name': 'University of Dodoma', 'region': 'Dodoma'},
            {'name': 'Mzumbe University', 'region': 'Morogoro'},
            {'name': 'Mkwawa University College of Education', 'region': 'Iringa'},
            {'name': 'St. Augustine University of Tanzania', 'region': 'Mwanza'},
            {'name': 'Tumaini University Makumira', 'region': 'Arusha'},
            {'name': 'Sebastian Kolowa Memorial University', 'region': 'Kilimanjaro'},
            {'name': 'Aga Khan University', 'region': 'Dar es Salaam'},
            {'name': 'Zanzibar University', 'region': 'Unguja North'},
            {'name': 'Institute of Finance Management', 'region': 'Dar es Salaam'},
            {'name': 'Mwalimu Nyerere Memorial Academy', 'region': 'Dar es Salaam'},
            {'name': 'Open University of Tanzania', 'region': 'Dar es Salaam'},
            {'name': 'Moshi Co-operative University', 'region': 'Kilimanjaro'},
            {'name': 'University of Iringa', 'region': 'Iringa'},
            {'name': 'Ruaha Catholic University', 'region': 'Iringa'},
            {'name': 'Teofilo Kisanji University', 'region': 'Mbeya'},
        ]

        self.stdout.write('\nCreating universities...')
        for univ_data in universities_data:
            region_name = univ_data['region']
            region = regions.get(region_name)
            
            if not region:
                self.stdout.write(self.style.WARNING(f'Region {region_name} not found for {univ_data["name"]}'))
                continue
            
            university, created = University.objects.get_or_create(
                name=univ_data['name'],
                defaults={'region': region}
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created university: {university.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'University already exists: {university.name}'))

        self.stdout.write(self.style.SUCCESS('\nInitial data population completed!'))

