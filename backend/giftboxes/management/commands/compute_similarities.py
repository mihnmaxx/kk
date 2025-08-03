"""
Management command to compute template similarities for recommendation system.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from giftboxes.services.recommendation_service import SimilarityCalculator


class Command(BaseCommand):
    help = 'Compute and store template similarities for recommendation system'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force recompute all similarities even if they exist',
        )
    
    def handle(self, *args, **options):
        self.stdout.write('Computing template similarities...')
        
        start_time = timezone.now()
        
        try:
            similarities_count = SimilarityCalculator.compute_all_similarities()
            
            end_time = timezone.now()
            duration = (end_time - start_time).total_seconds()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully computed {similarities_count} similarities in {duration:.2f} seconds'
                )
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error computing similarities: {str(e)}')
            )
