<?php
declare(strict_types=1);

final class Auth
{
    public function __construct(private string $username, private string $passwordHash)
    {
        if ($username === '' || (password_get_info($passwordHash)['algo'] ?? null) === null) {
            throw new InvalidArgumentException('Configuración de acceso inválida.');
        }
    }

    public function verify(string $username, string $password): bool
    {
        return $username !== '' && $password !== ''
            && hash_equals($this->username, $username)
            && password_verify($password, $this->passwordHash);
    }
}
