"""
Tests for country codes utility
"""
from django.test import TestCase
from utils.country_codes import (
    get_all_country_codes, get_country_by_code, 
    get_country_by_iso, get_country_by_name,
    format_phone_number, validate_phone_number
)


class CountryCodesTestCase(TestCase):
    """Test cases for country codes utility"""
    
    def test_get_all_country_codes(self):
        """Test getting all country codes"""
        country_codes = get_all_country_codes()
        self.assertIsInstance(country_codes, list)
        self.assertGreater(len(country_codes), 0)
        
        # Check structure of first country
        first_country = country_codes[0]
        self.assertIn('name', first_country)
        self.assertIn('iso', first_country)
        self.assertIn('code', first_country)
    
    def test_get_country_by_code(self):
        """Test getting country by phone code"""
        # Test with US code (both US and Canada share +1)
        us_country = get_country_by_code('+1')
        self.assertIsNotNone(us_country)
        # Since both US and Canada share +1, check for either
        self.assertIn(us_country['name'], ['United States', 'Canada'])
        self.assertIn(us_country['iso'], ['US', 'CA'])
        
        # Test with UK code
        uk_country = get_country_by_code('+44')
        self.assertIsNotNone(uk_country)
        self.assertEqual(uk_country['name'], 'United Kingdom')
        self.assertEqual(uk_country['iso'], 'GB')
        
        # Test with invalid code
        invalid_country = get_country_by_code('+999')
        self.assertIsNone(invalid_country)
    
    def test_get_country_by_iso(self):
        """Test getting country by ISO code"""
        # Test with US ISO
        us_country = get_country_by_iso('US')
        self.assertIsNotNone(us_country)
        self.assertEqual(us_country['code'], '+1')
        
        # Test with invalid ISO
        invalid_country = get_country_by_iso('XX')
        self.assertIsNone(invalid_country)
    
    def test_get_country_by_name(self):
        """Test getting country by name"""
        # Test with US name
        us_country = get_country_by_name('United States')
        self.assertIsNotNone(us_country)
        self.assertEqual(us_country['code'], '+1')
        self.assertEqual(us_country['iso'], 'US')
        
        # Test with case insensitive
        us_country_lower = get_country_by_name('united states')
        self.assertIsNotNone(us_country_lower)
        self.assertEqual(us_country_lower['code'], '+1')
        
        # Test with invalid name
        invalid_country = get_country_by_name('Invalid Country')
        self.assertIsNone(invalid_country)
    
    def test_format_phone_number(self):
        """Test phone number formatting"""
        # Test with country code
        formatted = format_phone_number('+1', '1234567890')
        self.assertEqual(formatted, '+11234567890')
        
        # Test without country code
        formatted_no_code = format_phone_number(None, '1234567890')
        self.assertEqual(formatted_no_code, '1234567890')
        
        # Test with existing + in phone number
        formatted_existing = format_phone_number('+1', '+1234567890')
        self.assertEqual(formatted_existing, '+11234567890')
        
        # Test with None phone number
        formatted_none = format_phone_number('+1', None)
        self.assertIsNone(formatted_none)
    
    def test_validate_phone_number(self):
        """Test phone number validation"""
        # Valid phone numbers
        self.assertTrue(validate_phone_number('1234567890'))
        self.assertTrue(validate_phone_number('+1234567890'))
        self.assertTrue(validate_phone_number('123-456-7890'))
        self.assertTrue(validate_phone_number('123 456 7890'))
        
        # Invalid phone numbers
        self.assertFalse(validate_phone_number('123'))  # Too short
        self.assertFalse(validate_phone_number('1234567890123456'))  # Too long
        self.assertFalse(validate_phone_number('abc123def'))  # Contains letters
        self.assertFalse(validate_phone_number(''))  # Empty
        self.assertFalse(validate_phone_number(None))  # None 