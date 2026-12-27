package com.climora.app.push

import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage

/**
 * Entry point for Firebase Cloud Messaging. Registration and notification handling are not
 * implemented: the registration API still needs the OD-06 spike. Nothing is logged.
 */
class ClimoraMessagingService : FirebaseMessagingService() {
    override fun onNewToken(token: String) = Unit

    override fun onMessageReceived(message: RemoteMessage) = Unit
}
