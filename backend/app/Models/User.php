<?php

namespace App\Models;

use App\Notifications\ResetPasswordNotification;
use App\Notifications\VerifyEmailNotification;
use Database\Factories\UserFactory;
use Illuminate\Auth\MustVerifyEmail as MustVerifyEmailTrait;
use Illuminate\Contracts\Auth\MustVerifyEmail;
use Illuminate\Database\Eloquent\Attributes\Fillable;
use Illuminate\Database\Eloquent\Attributes\Hidden;
use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Database\Eloquent\Relations\HasOne;
use Illuminate\Foundation\Auth\User as Authenticatable;
use Illuminate\Notifications\Notifiable;
use Laravel\Sanctum\HasApiTokens;

#[Fillable(['name', 'email', 'password', 'timezone'])]
#[Hidden(['password', 'remember_token'])]
class User extends Authenticatable implements MustVerifyEmail
{
    /** @use HasFactory<UserFactory> */
    use HasApiTokens, HasFactory, MustVerifyEmailTrait, Notifiable;

    public function sendEmailVerificationNotification(): void
    {
        $this->notify(new VerifyEmailNotification);
    }

    public function sendPasswordResetNotification($token): void
    {
        $this->notify(new ResetPasswordNotification($token));
    }

    /**
     * Get the user's preferences.
     */
    public function userPreference(): HasOne
    {
        return $this->hasOne(UserPreference::class);
    }

    /**
     * Get the user's saved location.
     */
    public function userLocation(): HasOne
    {
        return $this->hasOne(UserLocation::class);
    }

    /**
     * Get the user's alert rules.
     */
    public function alertRules(): HasMany
    {
        return $this->hasMany(AlertRule::class);
    }

    /**
     * Get the user's daily briefings.
     */
    public function dailyBriefings(): HasMany
    {
        return $this->hasMany(DailyBriefing::class);
    }

    /**
     * Get the user's application notification inbox.
     */
    public function inboxNotifications(): HasMany
    {
        return $this->hasMany(Notification::class);
    }

    /**
     * Get the user's push registrations.
     */
    public function pushRegistrations(): HasMany
    {
        return $this->hasMany(PushRegistration::class);
    }

    /**
     * Get the user's alert states.
     */
    public function alertStates(): HasMany
    {
        return $this->hasMany(AlertState::class);
    }

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'email_verified_at' => 'datetime',
            'password' => 'hashed',
            'consented_at' => 'datetime',
        ];
    }
}
