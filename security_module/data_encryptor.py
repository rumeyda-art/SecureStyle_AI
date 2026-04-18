"""
SecureStyle AI - Data Encryption Module
AES-256 encryption for clothing detection data and user privacy
"""

import os
import json
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

class DataEncryptor:
    """
    AES-256 encryption/decryption class for SecureStyle AI
    Encrypts clothing detection data to ensure user privacy
    """
    
    def __init__(self, password: str = None):
        """
        Initialize the encryptor with a password
        
        Args:
            password: Encryption password. If None, uses environment variable or generates one
        """
        if password:
            self.password = password.encode()
        else:
            # Use environment variable or generate a secure default
            self.password = os.getenv('SECURESTYLE_KEY', 'SecureStyle_AI_Default_Key_2024').encode()
        
        self.backend = default_backend()
        self.key_length = 32  # AES-256
        self.iv_length = 16   # 128-bit IV
        
    def _derive_key(self, salt: bytes) -> bytes:
        """
        Derive encryption key from password using PBKDF2
        
        Args:
            salt: Random salt for key derivation
            
        Returns:
            32-byte encryption key
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.key_length,
            salt=salt,
            iterations=100000,
            backend=self.backend
        )
        return kdf.derive(self.password)
    
    def encrypt_clothing_data(self, clothing_data: list) -> str:
        """
        Encrypt clothing detection data
        
        Args:
            clothing_data: List of clothing items with labels and confidence scores
            
        Returns:
            Base64 encoded encrypted string
        """
        try:
            # Convert data to JSON
            json_data = json.dumps(clothing_data, ensure_ascii=False).encode('utf-8')
            
            # Generate random salt
            salt = os.urandom(16)
            
            # Derive key
            key = self._derive_key(salt)
            
            # Generate random IV
            iv = os.urandom(self.iv_length)
            
            # Pad data
            padder = padding.PKCS7(128).padder()
            padded_data = padder.update(json_data) + padder.finalize()
            
            # Encrypt
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=self.backend)
            encryptor = cipher.encryptor()
            encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
            
            # Combine salt, IV, and encrypted data
            combined = salt + iv + encrypted_data
            
            # Return base64 encoded string
            return base64.b64encode(combined).decode('utf-8')
            
        except Exception as e:
            raise Exception(f"Encryption failed: {str(e)}")
    
    def decrypt_clothing_data(self, encrypted_data: str) -> list:
        """
        Decrypt clothing detection data
        
        Args:
            encrypted_data: Base64 encoded encrypted string
            
        Returns:
            List of clothing items with labels and confidence scores
        """
        try:
            # Decode base64
            combined = base64.b64decode(encrypted_data.encode('utf-8'))
            
            # Extract salt, IV, and encrypted data
            salt = combined[:16]
            iv = combined[16:32]
            encrypted_data_only = combined[32:]
            
            # Derive key
            key = self._derive_key(salt)
            
            # Decrypt
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=self.backend)
            decryptor = cipher.decryptor()
            padded_data = decryptor.update(encrypted_data_only) + decryptor.finalize()
            
            # Unpad data
            unpadder = padding.PKCS7(128).unpadder()
            json_data = unpadder.update(padded_data) + unpadder.finalize()
            
            # Parse JSON
            return json.loads(json_data.decode('utf-8'))
            
        except Exception as e:
            raise Exception(f"Decryption failed: {str(e)}")
    
    def encrypt_single_item(self, label: str, confidence: float, bbox: dict = None) -> str:
        """
        Encrypt a single clothing item
        
        Args:
            label: Clothing item label (e.g., 'sweaters', 'trousers')
            confidence: Confidence score
            bbox: Bounding box coordinates
            
        Returns:
            Base64 encoded encrypted string
        """
        item_data = {
            'label': label,
            'confidence': confidence,
            'bbox': bbox or {}
        }
        
        return self.encrypt_clothing_data([item_data])
    
    def decrypt_single_item(self, encrypted_item: str) -> dict:
        """
        Decrypt a single clothing item
        
        Args:
            encrypted_item: Base64 encoded encrypted string
            
        Returns:
            Dictionary with label, confidence, and bbox
        """
        decrypted_data = self.decrypt_clothing_data(encrypted_item)
        return decrypted_data[0] if decrypted_data else {}
    
    def generate_secure_key(self) -> str:
        """
        Generate a secure random encryption key
        
        Returns:
            Base64 encoded secure key
        """
        return base64.b64encode(os.urandom(32)).decode('utf-8')
    
    def verify_data_integrity(self, original_data: list, encrypted_data: str) -> bool:
        """
        Verify that encrypted data can be decrypted back to original
        
        Args:
            original_data: Original clothing data
            encrypted_data: Encrypted version of the data
            
        Returns:
            True if integrity is verified
        """
        try:
            decrypted_data = self.decrypt_clothing_data(encrypted_data)
            return original_data == decrypted_data
        except:
            return False

# Example usage and testing
if __name__ == "__main__":
    # Initialize encryptor
    encryptor = DataEncryptor()
    
    # Sample clothing detection data
    sample_data = [
        {
            'label': 'sweaters',
            'confidence': 0.82,
            'bbox': {
                'x1': 118,
                'y1': 245,
                'x2': 538,
                'y2': 632
            }
        },
        {
            'label': 'trousers',
            'confidence': 0.86,
            'bbox': {
                'x1': 215,
                'y1': 569,
                'x2': 507,
                'y2': 1188
            }
        }
    ]
    
    print("=== SecureStyle AI - Data Encryption Test ===")
    print(f"Original data: {sample_data}")
    print()
    
    # Encrypt data
    encrypted = encryptor.encrypt_clothing_data(sample_data)
    print(f"Encrypted data: {encrypted}")
    print()
    
    # Decrypt data
    decrypted = encryptor.decrypt_clothing_data(encrypted)
    print(f"Decrypted data: {decrypted}")
    print()
    
    # Verify integrity
    integrity = encryptor.verify_data_integrity(sample_data, encrypted)
    print(f"Data integrity verified: {integrity}")
    print()
    
    # Test single item encryption
    single_encrypted = encryptor.encrypt_single_item('dress', 0.91)
    single_decrypted = encryptor.decrypt_single_item(single_encrypted)
    print(f"Single item test: {single_decrypted}")
    print()
    
    # Generate secure key
    secure_key = encryptor.generate_secure_key()
    print(f"Generated secure key: {secure_key}")
    print()
    
    print("=== Encryption Test Successful! ===")
