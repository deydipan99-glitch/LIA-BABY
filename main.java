
import net.dv8tion.jda.api.JDABuilder;
import net.dv8tion.jda.api.events.message.MessageReceivedEvent;
import net.dv8tion.jda.api.hooks.ListenerAdapter;
public class Main extends ListenerAdapter {
public static void main(String[] args) {
JDABuilder.createDefault(" MTU3NzE2NzEyNDcwMTY0Mjc4Mg.GMMLvG.Ds9VxLbwk1q47Z5mCyUwhDzIg4sHM5fo2OJ4jA")
.addEventListeners(new Main())
.build();
}
@Override
public void onMessageReceived(MessageReceivedEvent event) {
if (event.getMessage().getContentRaw().startsWith("!play")) {
event.getChannel().sendMessage("गाने बजाने के लिए Lavaplayer सेटअप ज़रूरी है।").queue();
}
}
}
