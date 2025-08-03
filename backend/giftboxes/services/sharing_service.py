"""
Gift Box Sharing Service

This service handles sharing functionality for gift boxes.
"""

import uuid
from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from typing import Dict, Optional, List

from ..models import GiftBox, GiftBoxShare, ShareAnalytics, PreviewTheme


class SharingService:
    """Service for managing gift box sharing."""
    
    def __init__(self):
        self.base_url = getattr(settings, 'BASE_URL', 'https://kaydencekaiser.com')
    
    def create_share(self, gift_box: GiftBox, user=None, **kwargs) -> GiftBoxShare:
        """Create a new share for gift box."""
        share_data = {
            'gift_box': gift_box,
            'created_by': user,
            'share_type': kwargs.get('share_type', 'public'),
            'title': kwargs.get('title', ''),
            'message': kwargs.get('message', ''),
            'custom_background': kwargs.get('custom_background', ''),
            'password': kwargs.get('password', ''),
        }
        
        # Set expiration
        if kwargs.get('expires_in_days'):
            share_data['expires_at'] = timezone.now() + timedelta(days=kwargs['expires_in_days'])
        
        # Set view limit
        if kwargs.get('max_views'):
            share_data['max_views'] = kwargs['max_views']
        
        share = GiftBoxShare.objects.create(**share_data)
        
        # Log share creation
        self.log_analytics(share, 'share', user=user, metadata={
            'share_type': share.share_type,
            'has_expiration': bool(share.expires_at),
            'has_view_limit': bool(share.max_views)
        })
        
        return share
    
    def get_share_by_token(self, token: str) -> Optional[GiftBoxShare]:
        """Get share by token."""
        try:
            return GiftBoxShare.objects.select_related('gift_box', 'gift_box__template').get(
                share_token=token,
                is_active=True
            )
        except GiftBoxShare.DoesNotExist:
            return None
    
    def access_share(self, share: GiftBoxShare, password: str = None, user=None, 
                    request=None) -> tuple[bool, str, Optional[Dict]]:
        """Access a shared gift box."""
        # Check if share is accessible
        is_accessible, message = share.is_accessible()
        if not is_accessible:
            return False, message, None
        
        # Check password if required
        if share.share_type == 'password' and share.password:
            if not password or password != share.password:
                return False, "Incorrect password", None
        
        # Increment view count
        share.increment_view_count()
        
        # Log view
        self.log_analytics(share, 'view', user=user, request=request)
        
        # Return share data
        from .preview_service import PreviewService
        preview_service = PreviewService()
        preview_data = preview_service.generate_preview_data(share.gift_box)
        
        share_data = {
            'share': {
                'token': share.share_token,
                'title': share.title,
                'message': share.message,
                'created_at': share.created_at,
                'view_count': share.view_count,
                'creator': share.created_by.get_full_name() if share.created_by else 'Anonymous'
            },
            'preview': preview_data,
            'social_meta': share.get_social_meta()
        }
        
        return True, "Share accessed successfully", share_data
    
    def update_share(self, share: GiftBoxShare, **kwargs) -> GiftBoxShare:
        """Update share settings."""
        updatable_fields = ['title', 'message', 'custom_background', 'share_type', 
                           'password', 'expires_at', 'max_views', 'is_active']
        
        for field, value in kwargs.items():
            if field in updatable_fields:
                setattr(share, field, value)
        
        share.save()
        return share
    
    def delete_share(self, share: GiftBoxShare, user=None):
        """Delete a share."""
        # Log deletion
        self.log_analytics(share, 'delete', user=user)
        
        # Soft delete by deactivating
        share.is_active = False
        share.save()
    
    def get_user_shares(self, user, limit: int = 20) -> List[GiftBoxShare]:
        """Get shares created by user."""
        return GiftBoxShare.objects.filter(
            created_by=user,
            is_active=True
        ).select_related('gift_box', 'gift_box__template').order_by('-created_at')[:limit]
    
    def get_share_analytics(self, share: GiftBoxShare, days: int = 30) -> Dict:
        """Get analytics for a share."""
        since = timezone.now() - timedelta(days=days)
        
        analytics = ShareAnalytics.objects.filter(
            share=share,
            created_at__gte=since
        )
        
        stats = {
            'total_events': analytics.count(),
            'unique_visitors': analytics.values('ip_address').distinct().count(),
            'by_event_type': {},
            'by_platform': {},
            'by_day': {},
            'top_referrers': [],
            'conversion_rate': 0.0
        }
        
        # Events by type
        for event_type, _ in ShareAnalytics.EVENT_TYPES:
            count = analytics.filter(event_type=event_type).count()
            stats['by_event_type'][event_type] = count
        
        # Events by platform
        for platform, _ in ShareAnalytics.PLATFORMS:
            count = analytics.filter(platform=platform).count()
            stats['by_platform'][platform] = count
        
        # Daily stats
        from django.db.models import Count
        daily_stats = analytics.extra(
            select={'day': 'date(created_at)'}
        ).values('day').annotate(count=Count('id')).order_by('day')
        
        for stat in daily_stats:
            stats['by_day'][stat['day']] = stat['count']
        
        # Top referrers
        referrer_stats = analytics.exclude(
            referrer_url=''
        ).values('referrer_url').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        stats['top_referrers'] = list(referrer_stats)
        
        # Conversion rate
        views = stats['by_event_type'].get('view', 0)
        purchases = stats['by_event_type'].get('purchase', 0)
        if views > 0:
            stats['conversion_rate'] = (purchases / views) * 100
        
        return stats
    
    def log_analytics(self, share: GiftBoxShare, event_type: str, user=None, 
                     request=None, platform: str = 'web', metadata: Dict = None):
        """Log analytics event."""
        analytics_data = {
            'share': share,
            'event_type': event_type,
            'platform': platform,
            'user': user,
            'metadata': metadata or {}
        }
        
        if request:
            # Ensure session exists
            if not request.session.session_key:
                request.session.create()

            analytics_data.update({
                'session_key': request.session.session_key or '',
                'ip_address': self._get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', '')[:500],
                'referrer_url': request.META.get('HTTP_REFERER', ''),
            })
            
            # Extract UTM parameters
            analytics_data.update({
                'utm_source': request.GET.get('utm_source', ''),
                'utm_medium': request.GET.get('utm_medium', ''),
                'utm_campaign': request.GET.get('utm_campaign', ''),
            })
        
        ShareAnalytics.objects.create(**analytics_data)
    
    def _get_client_ip(self, request):
        """Get client IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def send_share_email(self, share: GiftBoxShare, recipient_email: str, 
                        sender_name: str = None, custom_message: str = None) -> bool:
        """Send share via email."""
        try:
            context = {
                'share': share,
                'sender_name': sender_name or 'Someone',
                'custom_message': custom_message,
                'share_url': share.get_share_url(),
                'preview_image_url': f"{self.base_url}/api/v1/giftboxes/{share.gift_box.id}/preview-image/"
            }
            
            subject = f"{sender_name or 'Someone'} shared a beautiful gift box with you!"
            
            # Render email templates
            html_content = render_to_string('emails/share_giftbox.html', context)
            text_content = render_to_string('emails/share_giftbox.txt', context)
            
            send_mail(
                subject=subject,
                message=text_content,
                html_message=html_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient_email],
                fail_silently=False
            )
            
            # Log email share
            self.log_analytics(share, 'share', platform='email', metadata={
                'recipient_email': recipient_email,
                'sender_name': sender_name
            })
            
            return True
            
        except Exception as e:
            print(f"Error sending share email: {e}")
            return False
    
    def generate_social_share_urls(self, share: GiftBoxShare) -> Dict[str, str]:
        """Generate social media share URLs."""
        share_url = share.get_share_url()
        title = share.title
        description = share.message or "Check out this beautiful gift box!"
        
        return {
            'facebook': f"https://www.facebook.com/sharer/sharer.php?u={share_url}",
            'twitter': f"https://twitter.com/intent/tweet?url={share_url}&text={title}",
            'whatsapp': f"https://wa.me/?text={title} {share_url}",
            'telegram': f"https://t.me/share/url?url={share_url}&text={title}",
            'linkedin': f"https://www.linkedin.com/sharing/share-offsite/?url={share_url}",
            'pinterest': f"https://pinterest.com/pin/create/button/?url={share_url}&description={description}"
        }
