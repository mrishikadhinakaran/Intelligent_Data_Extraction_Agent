import csv
import json
import os
import re
from typing import Dict, List, Any, Optional

class ImprovedDataExtractor:
    """
    An improved AI Agent that automatically reads CSV files and extracts key information such as:
    - Name
    - Email
    - Phone Number
    - Address
    """
    
    def __init__(self):
        # Define patterns for identifying columns
        self.name_patterns = [
            r'name', r'full\s*name', r'person\s*name', r'contact\s*name',
            r'first\s*name', r'last\s*name', r'customer\s*name', r'title'
        ]
        
        self.email_patterns = [
            r'email', r'e\-?mail', r'email\s*id', r'e\s*mail'
        ]
        
        self.phone_patterns = [
            r'phone', r'contact\s*number', r'mobile', r'telephone',
            r'cell', r'phone\s*number', r'mobile\s*number', r'fax'
        ]
        
        self.address_patterns = [
            r'address', r'location', r'residence', r'street',
            r'city', r'state', r'zip', r'postal', r'country'
        ]
        
        # Compiled regex patterns for faster matching
        self.compiled_name_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.name_patterns]
        self.compiled_email_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.email_patterns]
        self.compiled_phone_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.phone_patterns]
        self.compiled_address_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.address_patterns]
        
        # Regex patterns for extracting data
        self.email_regex = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        self.phone_regex = re.compile(r'(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})')
        self.address_regex = re.compile(r'\d+\s+[A-Za-z\s]+(?:,\s*[A-Za-z\s]+)*,\s*[A-Za-z]{2}\s+\d{5}')
    
    def identify_column_type(self, column_name: str) -> str:
        """Identify the type of data a column likely contains based on its name."""
        # Check for name patterns
        for pattern in self.compiled_name_patterns:
            if pattern.search(column_name):
                return 'name'
                
        # Check for email patterns
        for pattern in self.compiled_email_patterns:
            if pattern.search(column_name):
                return 'email'
                
        # Check for phone patterns
        for pattern in self.compiled_phone_patterns:
            if pattern.search(column_name):
                return 'phone'
                
        # Check for address patterns
        for pattern in self.compiled_address_patterns:
            if pattern.search(column_name):
                return 'address'
                
        return 'unknown'
    
    def extract_structured_data_from_json(self, data: dict) -> Dict[str, Any]:
        """Extract relevant information from a parsed JSON object."""
        extracted_data = {
            'name': '',
            'email': '',
            'phone': '',
            'address': ''
        }
        
        # Extract name from various possible fields
        if not extracted_data['name']:
            # Try to get name from domain or title
            domain = data.get('response_domain', '')
            if domain:
                extracted_data['name'] = domain.replace('.com', '').replace('.org', '').replace('.net', '').replace('.edu', '').title()
            
            title = data.get('page_head', {}).get('title', '')
            if title and not extracted_data['name']:
                # Extract organization name from title
                extracted_data['name'] = title.split('-')[0].strip()
        
        # Extract email from various possible fields
        if not extracted_data['email']:
            # Look in social media links
            social_media = data.get('social_media_links', {})
            for key, value in social_media.items():
                if isinstance(value, str):
                    # Look for email pattern in URLs
                    if 'mailto:' in value:
                        email_match = self.email_regex.search(value)
                        if email_match:
                            extracted_data['email'] = email_match.group()
                            break
        
        # Extract from page text which often contains contact info
        page_text = data.get('page_text', '')
        if page_text:
            # Look for emails
            if not extracted_data['email']:
                emails = self.email_regex.findall(page_text)
                if emails:
                    extracted_data['email'] = emails[0]  # Take the first email found
                    
            # Look for phone numbers
            if not extracted_data['phone']:
                phones = self.phone_regex.findall(page_text)
                if phones:
                    # Format the phone number
                    phone_parts = phones[0]
                    extracted_data['phone'] = f"({phone_parts[0]}) {phone_parts[1]}-{phone_parts[2]}"
            
            # Look for addresses in structured format
            if not extracted_data['address']:
                # Look for address patterns in the text
                address_matches = re.findall(r'Address\s+([^,]+,[^,]+,[A-Za-z]{2}\s+\d{5})', page_text)
                if address_matches:
                    extracted_data['address'] = address_matches[0]
                else:
                    # Try another pattern
                    address_matches = re.findall(r'(\d+\s+[A-Za-z\s]+(?:,\s*[A-Za-z\s]+)*,\s*[A-Za-z]{2}\s+\d{5})', page_text)
                    if address_matches:
                        extracted_data['address'] = address_matches[0]
        
        return extracted_data
    
    def extract_data_from_json_field(self, field_value: str) -> Dict[str, Any]:
        """Extract relevant information from a JSON field."""
        extracted_data = {
            'name': '',
            'email': '',
            'phone': '',
            'address': ''
        }
        
        try:
            # Parse JSON if it's a valid JSON string
            data = json.loads(field_value)
            return self.extract_structured_data_from_json(data)
        except json.JSONDecodeError:
            # If it's not valid JSON, treat as plain text
            text = str(field_value)
            
            # Extract email
            emails = self.email_regex.findall(text)
            if emails:
                extracted_data['email'] = emails[0]
                
            # Extract phone
            phones = self.phone_regex.findall(text)
            if phones:
                phone_parts = phones[0]
                extracted_data['phone'] = f"({phone_parts[0]}) {phone_parts[1]}-{phone_parts[2]}"
                
            # For name, use first few words if no specific pattern
            if not extracted_data['name'] and text.strip():
                words = text.split()
                extracted_data['name'] = ' '.join(words[:3]) if len(words) >= 3 else text.strip()
                
        return extracted_data
    
    def extract_data_from_plain_field(self, field_value: str, column_type: str) -> str:
        """Extract specific data from a plain text field based on its identified type."""
        if not field_value or not isinstance(field_value, str):
            return ''
            
        field_value = field_value.strip()
        
        if column_type == 'name':
            return field_value
            
        elif column_type == 'email':
            emails = self.email_regex.findall(field_value)
            return emails[0] if emails else field_value if '@' in field_value else ''
            
        elif column_type == 'phone':
            phones = self.phone_regex.findall(field_value)
            if phones:
                phone_parts = phones[0]
                return f"({phone_parts[0]}) {phone_parts[1]}-{phone_parts[2]}"
            return field_value if re.search(r'[0-9]', field_value) else ''
            
        elif column_type == 'address':
            # Simple address validation
            if re.search(r'[0-9].*[A-Za-z]', field_value) and len(field_value) > 10:
                return field_value
            return ''
            
        else:
            return field_value
    
    def process_csv_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Process a CSV file and extract key information."""
        extracted_records = []
        
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as csvfile:
            # Try to detect the dialect
            try:
                dialect = csv.Sniffer().sniff(csvfile.read(1024))
                csvfile.seek(0)
                reader = csv.DictReader(csvfile, dialect=dialect)
            except:
                # Fallback to default
                csvfile.seek(0)
                reader = csv.DictReader(csvfile)
            
            # Identify column types
            column_types = {}
            if reader.fieldnames:
                for column in reader.fieldnames:
                    column_types[column] = self.identify_column_type(column)
            
            # Process each row
            for row_num, row in enumerate(reader, 1):
                try:
                    extracted_record = {
                        'name': '',
                        'email': '',
                        'phone': '',
                        'address': ''
                    }
                    
                    # Process each field in the row
                    for column, value in row.items():
                        if value is None:
                            continue
                            
                        column_type = column_types.get(column, 'unknown')
                        
                        # If this is a JSON-like field (based on first character)
                        if isinstance(value, str) and value.startswith('{') and value.endswith('}'):
                            # Extract data from JSON field
                            json_data = self.extract_data_from_json_field(value)
                            
                            # Update our record with any found data
                            for key in extracted_record:
                                if json_data[key] and not extracted_record[key]:
                                    extracted_record[key] = json_data[key]
                        else:
                            # Handle plain text fields
                            extracted_value = self.extract_data_from_plain_field(str(value), column_type)
                            
                            # Map to appropriate field based on column type
                            if column_type == 'name' and not extracted_record['name']:
                                extracted_record['name'] = extracted_value
                            elif column_type == 'email' and not extracted_record['email']:
                                extracted_record['email'] = extracted_value
                            elif column_type == 'phone' and not extracted_record['phone']:
                                extracted_record['phone'] = extracted_value
                            elif column_type == 'address' and not extracted_record['address']:
                                extracted_record['address'] = extracted_value
                            elif column_type == 'unknown':
                                # For unknown columns, try to infer what they might contain
                                if not extracted_record['email'] and '@' in str(value) and '.' in str(value):
                                    emails = self.email_regex.findall(str(value))
                                    if emails:
                                        extracted_record['email'] = emails[0]
                                
                                # Try to extract phone if it looks like one
                                if not extracted_record['phone'] and re.search(r'[0-9]{3}.*[0-9]{3}.*[0-9]{4}', str(value)):
                                    phones = self.phone_regex.findall(str(value))
                                    if phones:
                                        phone_parts = phones[0]
                                        extracted_record['phone'] = f"({phone_parts[0]}) {phone_parts[1]}-{phone_parts[2]}'
                    
                    # Only add record if we have at least one piece of information
                    if any(extracted_record.values()):
                        extracted_records.append(extracted_record)
                        
                except Exception as e:
                    print(f"Warning: Error processing row {row_num} in {file_path}: {str(e)}")
                    continue
        
        return extracted_records
    
    def save_to_csv(self, records: List[Dict[str, Any]], output_file: str):
        """Save extracted records to a new CSV file."""
        if not records:
            print("No records to save.")
            return
            
        fieldnames = ['Name', 'Email', 'Phone Number', 'Address']
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for record in records:
                # Map our internal keys to the desired column names
                mapped_record = {
                    'Name': record.get('name', ''),
                    'Email': record.get('email', ''),
                    'Phone Number': record.get('phone', ''),
                    'Address': record.get('address', '')
                }
                writer.writerow(mapped_record)
        
        print(f"Saved {len(records)} records to {output_file}")
    
    def process_folder(self, folder_path: str, output_file: str = 'Extracted_Info.csv'):
        """Process all CSV files in a folder and save extracted information."""
        all_records = []
        
        # Find all CSV files in the folder
        for filename in os.listdir(folder_path):
            if filename.lower().endswith('.csv'):
                file_path = os.path.join(folder_path, filename)
                print(f"Processing {filename}...")
                
                try:
                    records = self.process_csv_file(file_path)
                    all_records.extend(records)
                    print(f"Extracted {len(records)} records from {filename}")
                except Exception as e:
                    print(f"Error processing {filename}: {str(e)}")
        
        # Save all records to the output file
        output_path = os.path.join(folder_path, output_file)
        self.save_to_csv(all_records, output_path)
        print(f"Extraction complete. Total records: {len(all_records)}")

def main():
    """Main function to run the data extraction agent."""
    extractor = ImprovedDataExtractor()
    
    # Process the current folder
    folder_path = '/Users/mrishikadhinakaran/TASK2'
    extractor.process_folder(folder_path)
    
    print("Data extraction completed successfully!")

if __name__ == "__main__":
    main()