"""
AES-256-GCM Encryption Module for Database Layer
Implements authenticated encryption for sensitive student data
"""
import os
import base64
import secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class AESCrypto:
    """
    AES-256-GCM encryption for database-level encryption.
    
    This provides:
    - Confidentiality: Data is encrypted and unreadable without the key
    - Integrity: Any tampering with ciphertext will be detected
    - Authentication: Verifies the data came from a trusted source
    """
    
    NONCE_SIZE = 12  # 96 bits recommended for GCM
    KEY_SIZE = 32    # 256 bits for AES-256
    
    def __init__(self, key: bytes = None, password: str = None, salt: bytes = None):
        """
        Initialize with either a raw key or derive from password.
        
        Args:
            key: 32-byte encryption key (if provided, password/salt ignored)
            password: Password to derive key from
            salt: Salt for key derivation (generates random if not provided)
        """
        if key:
            if len(key) != self.KEY_SIZE:
                raise ValueError(f"Key must be {self.KEY_SIZE} bytes")
            self._key = key
        elif password:
            self._salt = salt or secrets.token_bytes(16)
            self._key = self._derive_key(password, self._salt)
        else:
            # Generate random key if none provided
            self._key = secrets.token_bytes(self.KEY_SIZE)
        
        self._aesgcm = AESGCM(self._key)
    
    def _derive_key(self, password: str, salt: bytes) -> bytes:
        """Derive encryption key from password using PBKDF2."""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.KEY_SIZE,
            salt=salt,
            iterations=100000,
        )
        return kdf.derive(password.encode())
    
    def encrypt(self, plaintext: str) -> str:
        """
        Encrypt plaintext string and return base64-encoded ciphertext.
        
        Returns: base64(nonce + ciphertext + tag)
        """
        if not plaintext:
            return plaintext
            
        nonce = secrets.token_bytes(self.NONCE_SIZE)
        plaintext_bytes = plaintext.encode('utf-8')
        
        # Encrypt with authentication tag included
        ciphertext = self._aesgcm.encrypt(nonce, plaintext_bytes, None)
        
        # Combine nonce + ciphertext for storage
        encrypted_data = nonce + ciphertext
        return base64.b64encode(encrypted_data).decode('ascii')
    
    def decrypt(self, ciphertext_b64: str) -> str:
        """
        Decrypt base64-encoded ciphertext and return plaintext string.
        
        Args:
            ciphertext_b64: base64(nonce + ciphertext + tag)
        
        Returns: Original plaintext string
        """
        if not ciphertext_b64:
            return ciphertext_b64
            
        try:
            encrypted_data = base64.b64decode(ciphertext_b64)
            
            # Extract nonce and ciphertext
            nonce = encrypted_data[:self.NONCE_SIZE]
            ciphertext = encrypted_data[self.NONCE_SIZE:]
            
            # Decrypt and verify authentication tag
            plaintext_bytes = self._aesgcm.decrypt(nonce, ciphertext, None)
            return plaintext_bytes.decode('utf-8')
        except Exception as e:
            raise ValueError(f"Decryption failed: {e}")
    
    def get_key_base64(self) -> str:
        """Return the encryption key as base64 string (for secure storage)."""
        return base64.b64encode(self._key).decode('ascii')
    
    @classmethod
    def from_base64_key(cls, key_b64: str) -> 'AESCrypto':
        """Create instance from base64-encoded key."""
        key = base64.b64decode(key_b64)
        return cls(key=key)
    
    @classmethod
    def generate_key(cls) -> str:
        """Generate a new random key and return as base64."""
        key = secrets.token_bytes(cls.KEY_SIZE)
        return base64.b64encode(key).decode('ascii')


# Singleton instance for application use
_crypto_instance = None

def get_crypto() -> AESCrypto:
    """Get the application's crypto instance."""
    global _crypto_instance
    if _crypto_instance is None:
        key_b64 = os.environ.get('ENCRYPTION_KEY')
        if key_b64:
            _crypto_instance = AESCrypto.from_base64_key(key_b64)
        else:
            # Generate and log new key (in production, store securely!)
            _crypto_instance = AESCrypto()
            print(f"[WARNING] Generated new encryption key: {_crypto_instance.get_key_base64()}")
            print("[WARNING] Set ENCRYPTION_KEY env var to persist data across restarts!")
    return _crypto_instance


def encrypt_field(value: str) -> str:
    """Encrypt a single field value."""
    return get_crypto().encrypt(value)


def decrypt_field(value: str) -> str:
    """Decrypt a single field value."""
    return get_crypto().decrypt(value)
