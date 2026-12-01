LIA-BOT/
├── src/
│   └── main/
│       └── java/
│           └── com/LIA/
│               ├── Main.java
│               ├── Music.java
│               ├── RoleManager.java
│               └── Commands.java
├── build.gradle
└── config.properties

plugins {
    id 'java'
    id 'application'
}

group = 'com.nova'
version = '1.0'

repositories {
    mavenCentral()
}

dependencies {
    implementation 'net.dv8tion:JDA:6.3.0'
}

application {
    mainClass = 'com.LIA.Main'}

package com.LIA;

import net.dv8tion.jda.api.JDABuilder;
import net.dv8tion.jda.api.entities.Activity;
import net.dv8tion.jda.api.requests.GatewayIntent;

public class Main {

    public static void main(String[] args) {

        String token = System.getenv("DISCORD_TOKEN");

        if (token == null || token.isBlank()) {
            throw new IllegalStateException(
                "DISCORD_TOKEN environment variable missing"
            );
        }

        JDABuilder.createDefault(token)
            .enableIntents(GatewayIntent.GUILD_MEMBERS)
            .setActivity(Activity.listening("Music"))
            .addEventListeners(
                new Commands(),
                new RoleManager()
            )
            .build();
    }
}



package com.LIA;

import net.dv8tion.jda.api.events.interaction.command.SlashCommandInteractionEvent;
import net.dv8tion.jda.api.hooks.ListenerAdapter;
import net.dv8tion.jda.api.entities.Member;
import net.dv8tion.jda.api.entities.Role;

public class RoleManager extends ListenerAdapter {

    @Override
    public void onSlashCommandInteraction(
        SlashCommandInteractionEvent event
    ) {
        if (!event.getName().equals("role")) return;

        String action = event.getSubcommandName();

        if (action == null) return;

        Member member = event.getOption("member") != null
            ? event.getOption("member").getAsMember()
            : null;

        Role role = event.getOption("role") != null
            ? event.getOption("role").getAsRole()
            : null;

        if (member == null || role == null) {
            event.reply("Member aur Role select karo.")
                .setEphemeral(true).queue();
            return;
        }

        switch (action) {
            case "add" ->
                event.getGuild().addRoleToMember(member, role)
                    .queue(
                        success -> event.reply("Role added!")
                            .setEphemeral(true).queue(),
                        error -> event.reply("Role add nahi hua.")
                            .setEphemeral(true).queue()
                    );

            case "remove" ->
                event.getGuild().removeRoleFromMember(member, role)
                    .queue(
                        success -> event.reply("Role removed!")
                            .setEphemeral(true).queue(),
                        error -> event.reply("Role remove nahi hua.")
                            .setEphemeral(true).queue()
                    );
        }
    }
}
